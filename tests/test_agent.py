from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from assistant.agent import FALLBACK_REPLY, ToolCallingAgent
from assistant.tools import ALL_TOOLS

from .conftest import FakeLLM, ai_text, ai_tool_call, forever


def make_agent(llm, **kw):
    return ToolCallingAgent(llm, ALL_TOOLS, "You are a test assistant.", **kw)


def test_no_tool_means_exactly_one_llm_call():
    llm = FakeLLM([ai_text("Hi there")])
    assert make_agent(llm).run("hello") == "Hi there"
    # fix #2: no redundant final call
    assert len(llm.calls) == 1


def test_system_prompt_is_a_real_system_message():
    llm = FakeLLM([ai_text("ok")])
    make_agent(llm).run("hello")
    assert isinstance(llm.calls[0][0], SystemMessage)


def test_tool_call_then_final_answer():
    llm = FakeLLM(
        [ai_tool_call("say_hello", {"name": "Amr"}), ai_text("Greeted Amr")])
    assert make_agent(llm).run("say hello to Amr") == "Greeted Amr"
    tool_msg = llm.calls[1][-1]
    assert isinstance(tool_msg, ToolMessage)
    assert tool_msg.content == "Hello, Amr!" and tool_msg.tool_call_id == "call_1"


def test_unknown_tool_is_reported_to_the_model_not_raised():
    llm = FakeLLM([ai_tool_call("fly_to_moon", {}),
                  ai_text("Sorry, I can't do that")])
    assert make_agent(llm).run("go") == "Sorry, I can't do that"
    tool_msg = llm.calls[1][-1]
    assert tool_msg.status == "error" and "unknown tool" in tool_msg.content.lower()


def test_tool_validation_error_does_not_crash_the_agent():
    llm = FakeLLM(
        [ai_tool_call("calculate_bmi", {"weight": 70, "height": 0}), ai_text(
            "Height must be > 0")]
    )
    assert make_agent(llm).run("bmi?") == "Height must be > 0"
    assert llm.calls[1][-1].status == "error"


def test_max_iterations_stops_infinite_loops():
    llm = FakeLLM(forever(ai_tool_call("get_current_date", {})))
    agent = make_agent(llm, max_iterations=3)
    assert agent.run("date?") == FALLBACK_REPLY
    assert len(llm.calls) == 3


def test_memory_persists_between_runs_and_reset_clears_it():
    llm = FakeLLM([ai_text("Nice to meet you Ahmed"),
                  ai_text("Your name is Ahmed")])
    agent = make_agent(llm)
    agent.run("My name is Ahmed")
    agent.run("What is my name?")
    second_call_texts = [m.content for m in llm.calls[1]
                         if isinstance(m, HumanMessage)]
    assert second_call_texts == ["My name is Ahmed", "What is my name?"]
    agent.reset()
    assert agent.history == []


def test_history_trimming_never_starts_with_orphan_tool_message():
    llm = FakeLLM(
        [ai_tool_call("say_hello", {"name": "A"}), ai_text("done")] * 5
    )
    agent = make_agent(llm, max_history_messages=5)
    for _ in range(5):
        agent.run("hi")
    assert isinstance(agent.history[0], HumanMessage)
