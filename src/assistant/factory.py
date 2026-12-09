from collections.abc import Callable

from .agent import ToolCallingAgent
from .config import Settings
from .llm import get_llm
from .prompts import SYSTEM_PROMPT
from .tools import ALL_TOOLS

def make_agent_factory(settings: Settings) -> Callable[[], ToolCallingAgent]:
    """Create the LLM client ONCE, return a function that builds a fresh agent
    (= fresh memory) on demand. One agent per chat session."""
    llm = get_llm(settings)

    def factory() -> ToolCallingAgent:
        return ToolCallingAgent(
            llm,
            ALL_TOOLS,
            SYSTEM_PROMPT,
            settings.max_iterations,
            settings.max_history_messages,
        )

    return factory
