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
        s.max_iterations,
        s.max_history_messages
    )
    print("Smart Personal Assistant (type 'exit' to quit, 'reset' to clear memory)")
    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not query:
            continue
        if query.lower() in {"exit", "quit"}:
            break
        if query.lower() == "reset":
            agent.reset()
            print("Memory cleared.")
            continue
        print("Assistant:", agent.run(query))


if __name__ == "__main__":
    main()
