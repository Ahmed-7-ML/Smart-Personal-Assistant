import pytest
from fastapi.testclient import TestClient

from assistant.agent import ToolCallingAgent
from assistant.api.main import create_app
from assistant.api.sessions import SessionStore
from assistant.config import Settings
from assistant.tools import ALL_TOOLS

from .conftest import FakeLLM, ai_text, ai_tool_call


class BrokenLLM:
    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        raise RuntimeError("provider is down")


def build_client(script_factory):
    """script_factory() -> list of scripted responses for ONE new session."""
    created = []

    def agent_factory():
        llm = FakeLLM(script_factory())
        created.append(llm)
        return ToolCallingAgent(llm, ALL_TOOLS, "test prompt")

    app = create_app(agent_factory=agent_factory,
                     settings=Settings(frontend_dist="/nonexistent"))
    return TestClient(app), created


def test_health_and_tools():
    with build_client(lambda: [])[0] as client:
        assert client.get("/api/health").json()["status"] == "ok"
        names = {t["name"] for t in client.get("/api/tools").json()}
        assert names == {"say_hello", "calculate_growth",
                         "get_current_date", "calculate_bmi"}


def test_chat_without_tools():
    client, _ = build_client(lambda: [ai_text("Hi!")])
    with client:
        body = client.post("/api/chat", json={"message": "hello"}).json()
    assert body["reply"] == "Hi!" and body["tool_calls"] == [
    ] and body["session_id"]


def test_chat_reports_tool_calls():
    client, _ = build_client(
        lambda: [ai_tool_call(
            "say_hello", {"name": "Amr"}), ai_text("Greeted Amr")]
    )
    with client:
        body = client.post(
            "/api/chat", json={"message": "say hello to Amr"}).json()
    assert body["reply"] == "Greeted Amr"
    assert body["tool_calls"] == [
        {"name": "say_hello", "args": {"name": "Amr"},
            "result": "Hello, Amr!", "status": "success"}
    ]


def test_tool_error_is_visible_but_not_a_crash():
    client, _ = build_client(
        lambda: [ai_tool_call(
            "calculate_bmi", {"weight": 70, "height": 0}), ai_text("Invalid height")]
    )
    with client:
        res = client.post("/api/chat", json={"message": "bmi"})
    assert res.status_code == 200
    assert res.json()["tool_calls"][0]["status"] == "error"


def test_same_session_shares_memory_and_new_session_is_isolated():
    client, created = build_client(lambda: [ai_text("one"), ai_text("two")])
    with client:
        first = client.post(
            "/api/chat", json={"message": "My name is Ahmed"}).json()
        sid = first["session_id"]
        client.post(
            "/api/chat", json={"message": "What is my name?", "session_id": sid})
        assert len(created) == 1                       # same agent reused
        seen = [m.content for m in created[0].calls[1] if m.type == "human"]
        assert seen == ["My name is Ahmed", "What is my name?"]

        other = client.post("/api/chat", json={"message": "hi"}).json()
        assert other["session_id"] != sid and len(created) == 2


def test_delete_session_resets_memory():
    client, created = build_client(lambda: [ai_text("a")])
    with client:
        sid = client.post(
            "/api/chat", json={"message": "hi"}).json()["session_id"]
        assert client.delete(f"/api/sessions/{sid}").status_code == 204
        assert client.delete(
            f"/api/sessions/{sid}").status_code == 204   # idempotent
        client.post(
            "/api/chat", json={"message": "hi again", "session_id": sid})
        # a brand-new agent was created
        assert len(created) == 2


@pytest.mark.parametrize("payload", [{"message": ""}, {"message": "   "}, {},
                                     {"message": "x" * 4001},
                                     {"message": "hi", "session_id": "bad id!"}])
def test_validation_errors_return_422(payload):
    client, _ = build_client(lambda: [ai_text("x")])
    with client:
        assert client.post("/api/chat", json=payload).status_code == 422


def test_llm_failure_returns_502_with_safe_message():
    app = create_app(
        agent_factory=lambda: ToolCallingAgent(BrokenLLM(), ALL_TOOLS, "p"),
        settings=Settings(frontend_dist="/nonexistent"),
    )
    with TestClient(app) as client:
        res = client.post("/api/chat", json={"message": "hi"})
    assert res.status_code == 502
    assert "provider is down" not in res.text          # internal error is not leaked


def test_session_store_evicts_least_recently_used():
    store = SessionStore(lambda: ToolCallingAgent(
        FakeLLM([]), ALL_TOOLS, "p"), max_sessions=2)
    store.get_or_create("a")
    store.get_or_create("b")
    store.get_or_create("a")           # touch a -> b is now the oldest
    store.get_or_create("c")
    assert len(store) == 2
    sid_b_session = store.get_or_create(
        "b")[1]        # b was evicted -> recreated
    assert sid_b_session.agent.history == []
