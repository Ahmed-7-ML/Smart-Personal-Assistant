from langchain_core.tools import tool

@tool
def say_hello(name: str) -> str:
    """Return a Greeting Message to a user."""
    return f"Hello, {name}!"
