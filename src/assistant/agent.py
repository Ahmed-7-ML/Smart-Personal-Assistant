import logging
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import (
    HumanMessage, SystemMessage, ToolMessage, BaseMessage
)

logger = logging.getLogger(__name__)
FALLBACK_REPLY = "Sorry, I couldn't finish that request within the step limit."

class ToolCallingAgent:
    def __init__(
        self, 
        llm: BaseChatModel,
        tools: list,
        system_prompt: str,
        max_iterations: int = 5,
        max_history_messages: int = 40
    ):
        # LLM With Tools
        self.llm = llm.bind_tools(tools)
        self.tools_by_name = {t.name: t for t in tools}
        self.system = SystemMessage(content=system_prompt)
        self.max_iterations = max_iterations
        self.max_history_messages = max_history_messages
        # Memory without the System Message
        self.history: list[BaseMessage] = []

    def run(self, user_query: str) -> str:
        messages = [
            self.system,
            *self.history,
            HumanMessage(content=user_query)
        ]
        for step in range(self.max_iterations):
            response = self.llm.invoke(messages)
            messages.append(response)
            
            if not response.tool_calls:
                self._save_history(messages)
                return response.content

            # IF Tool Calls Exist
            for call in response.tool_calls:
                logger.info("step=%d tool=%s args=%s", step, call["name"], call["args"])
                messages.append(self._execute(call))
        
        self._save_history(messages)
        return FALLBACK_REPLY

    def reset(self) -> None:
        self.history = []

    def _execute(self, call: dict) -> ToolMessage:
        tool = self.tools_by_name.get(call['name'])
        if tool is None:
            return ToolMessage(
                content=f"Unknown tool '{call['name']}'. "
                f"Available: {list(self.tools_by_name)}",
                tool_call_id=call["id"], status="error",
            )
        try:
            # returns a ToolMessage directly
            return tool.invoke(call)
        except Exception as exc:                 # let the model see the error and recover
            logger.exception("Tool %s failed", call["name"])
            return ToolMessage(
                content=f"Error: {exc}",
                tool_call_id=call["id"],
                status="error",
            )

    def _save_history(self, messages: list[BaseMessage]) -> None:
        history = messages[1:]
        if len(history) > self.max_history_messages:
            history = history[-self.max_history_messages:]
            # start from a user turn, never mid tool-call
            for i, msg in enumerate(history):
                if isinstance(msg, HumanMessage):
                    history = history[i:]
                    break
            else:
                history = []
        self.history = history
