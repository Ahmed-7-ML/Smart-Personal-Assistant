import logging
import json
from dataclasses import dataclass
from typing import Literal
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import (
    HumanMessage, SystemMessage, ToolMessage, BaseMessage
)

logger = logging.getLogger(__name__)
FALLBACK_REPLY = "Sorry, I couldn't finish that request within the step limit."


@dataclass
class ToolCallRecord:
    name: str
    args: dict
    result: str
    status: Literal["success", "error"]


@dataclass
class AgentResult:
    reply: str
    steps: list[ToolCallRecord]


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
        """
        CLI-compatible method.
        Returns only the final assistant reply.
        """
        result = self.run_detailed(user_query)
        return result.reply

    def run_detailed(self, user_query: str) -> AgentResult:
        """
        Executes the agent loop and returns:
        - Final assistant reply
        - Tool execution details
        """
        messages = [
            self.system,
            *self.history,
            HumanMessage(content=user_query)
        ]
        steps: list[ToolCallRecord] = []

        for iteration in range(self.max_iterations):
            response = self.llm.invoke(messages)
            messages.append(response)

            # No tool calls: the LLM has produced its final answer.
            if not response.tool_calls:
                self._save_history(messages)
                return AgentResult(
                    reply=self._content_to_text(response.content),
                    steps=steps
                )

            # Execute all requested tools.
            for call in response.tool_calls:
                logger.info(
                    "iteration=%s tool=%s args=%s",
                    iteration,
                    call["name"],
                    call["args"],
                )
                tool_message, record = self._execute(call)
                messages.append(tool_message)
                steps.append(record)

        # Maximum number of iterations reached.
        self._save_history(messages)
        return AgentResult(
            reply=FALLBACK_REPLY,
            steps=steps,
        )

    def _execute(self, call: dict,) -> tuple[ToolMessage, ToolCallRecord]:
        tool_name = call["name"]
        tool_args = call.get("args", {})
        tool_call_id = call["id"]
        tool = self.tools_by_name.get(tool_name)

        # Unknown tool
        if tool is None:
            error_message = (
                f"Unknown tool '{tool_name}'. "
                f"Available tools: {list(self.tools_by_name)}"
            )

            record = ToolCallRecord(
                name=tool_name,
                args=tool_args,
                result=error_message,
                status="error",
            )

            return (
                ToolMessage(
                    content=error_message,
                    tool_call_id=tool_call_id,
                    name=tool_name,
                    status="error",
                ),
                record,
            )

        # Execute known tool
        try:
            result = tool.invoke(tool_args)
            result_text = self._content_to_text(result)

            record = ToolCallRecord(
                name=tool_name,
                args=tool_args,
                result=result_text,
                status="success",
            )

            return (
                ToolMessage(
                    content=result_text,
                    tool_call_id=tool_call_id,
                    name=tool_name,
                    status="success",
                ),
                record,
            )

        except Exception as exc:
            logger.exception(
                "Tool execution failed: %s",
                tool_name,
            )

            error_message = f"Error executing {tool_name}: {exc}"

            record = ToolCallRecord(
                name=tool_name,
                args=tool_args,
                result=error_message,
                status="error",
            )

            return (
                ToolMessage(
                    content=error_message,
                    tool_call_id=tool_call_id,
                    name=tool_name,
                    status="error",
                ),
                record,
            )

    @staticmethod
    def _content_to_text(content) -> str:
        """
        Converts tool or model output into a string
        suitable for the API response.
        """
        if isinstance(content, str):
            return content

        if content is None:
            return ""

        try:
            return json.dumps(
                content,
                ensure_ascii=False,
                default=str,
            )
        except (TypeError, ValueError):
            return str(content)

    def reset(self) -> None:
        """Clear conversation memory."""
        self.history = []

    def _save_history(self, messages: list[BaseMessage], c) -> None:
        # Exclude the system message.
        history = messages[1:]

        if len(history) > self.max_history_messages:
            history = history[-self.max_history_messages:]

            # Never start history with an orphan tool message.
            for index, message in enumerate(history):
                if isinstance(message, HumanMessage):
                    history = history[index:]
                    break
            else:
                history = []

        self.history = history
