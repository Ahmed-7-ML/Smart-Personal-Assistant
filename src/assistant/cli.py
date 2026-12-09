"""CLI Entry Point"""
import logging
from .config import get_settings
from .llm import get_llm
from .prompts import SYSTEM_PROMPT
from .agent import ToolCallingAgent
from .tools import ALL_TOOLS

def main() -> None:
    logging.basicConfig(level=logging.INFO)
    s = get_settings()
    agent = ToolCallingAgent(
        get_llm(s), 
        ALL_TOOLS,
        SYSTEM_PROMPT,
        s.max_iterations
    )
    print("Smart Personal Assistant (type 'exit' to quit)")
    while (q := input("You: ").strip().lower()) not in {"exit", "quit"}:
        print("Assistant:", agent.run(q))

if __name__ == "__main__":
    main()
