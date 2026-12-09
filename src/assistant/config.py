from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    provider: Literal['groq', 'ollama'] = 'groq'
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"
    ollama_model: str = "qwen3.5:2b"
    temperature: float = 0.2
    max_iterations: int = 5
    max_history_messages: int = 40


@lru_cache
def get_settings() -> Settings:
    return Settings()
