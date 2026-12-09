import logging
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import (
    HumanMessage, SystemMessage, ToolMessage, BaseMessage
)

logger = logging.getLogger(__name__)

class ToolCallingAgent:
    def __init__(self, llm: BaseChatModel, tools: list, system_prompt: str, max_iterations: int = 5):
        # LLM With Tools
        self.llm = llm.bind_tools(tools)
        self.tools_by_name = [t.name for t in tools]
        self.system = SystemMessage(content=system_prompt)
        self.max_iterations = max_iterations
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
                # Final Answer, No Extra LLM Calls
                self.history = messages[1: ] # Without System Prompt
                return response.content

            # IF Tool Calls Exist
            for call in response.tool_calls:
                logger.info("step=%d tool=%s args=%s", step, call["name"], call["args"])
                messages.append(self._execute(call))
        
        self.history = messages[1: ]
        return "Sorry, I couldn't finish that request within the step limit."

    def _execute(self, call:dict) -> ToolMessage:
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
