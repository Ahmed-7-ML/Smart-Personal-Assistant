"""LLM Factory Design Pattern"""

from langchain_core.language_models import BaseChatModel
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from .config import get_settings

settings = get_settings()

def get_llm() -> BaseChatModel:
    if settings.provider == 'groq':
        return ChatGroq(
            model=settings.groq_model,
            temperature=settings.temperature,
            max_tokens=2048,
            max_retries=2,
            api_key=settings.groq_api_key,
        )
    return ChatOllama(
        model=settings.ollama_model,
        temperature=settings.temperature
    )
