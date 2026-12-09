"""Catches the 'it imports but crashes at startup' class of bugs."""
from assistant.cli import main  # noqa: F401  (import itself must work)
from assistant.config import Settings
from assistant.llm import get_llm


def test_get_llm_takes_settings_and_builds_both_providers():
    assert get_llm(Settings(provider="groq", groq_api_key="x")) is not None
    assert get_llm(Settings(provider="ollama")) is not None


def test_missing_groq_key_gives_clear_error():
    import pytest

    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        get_llm(Settings(provider="groq", groq_api_key=None, _env_file=None))
