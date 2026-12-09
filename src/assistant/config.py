from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )
    # LLM Provider
    provider: Literal['groq', 'ollama'] = 'groq'

    # Groq
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"

    # Ollama
    ollama_model: str = "qwen3.5:2b"

    # Model Parameters
    temperature: float = 0.2
    max_iterations: int = 5
    max_history_messages: int = 40

    # API Settings
    cors_origins: list[str] = ["http://localhost:5173"]   # Vite dev server
    max_sessions: int = 100     # in-memory chat sessions kept

    # Frontend Build Directory
    frontend_dist: str = "frontend/dist"     # served at "/" if it exists


@lru_cache
def get_settings() -> Settings:
    return Settings()
