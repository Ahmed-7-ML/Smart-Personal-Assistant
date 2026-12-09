import itertools

from langchain_core.messages import AIMessage


class FakeLLM:
    """Scripted stand-in for a chat model: no network, fully deterministic."""

    def __init__(self, responses):
        self._it = iter(responses) if not hasattr(
            responses, "__next__") else responses
        # every message list the agent sent
        self.calls: list[list] = []

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.calls.append(list(messages))
        # StopIteration => agent made an unexpected call
        return next(self._it)


def ai_text(text: str) -> AIMessage:
    return AIMessage(content=text)


def ai_tool_call(name: str, args: dict, call_id: str = "call_1") -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[{"name": name, "args": args,
                     "id": call_id, "type": "tool_call"}],
    )


def forever(message: AIMessage):
    return itertools.cycle([message])
