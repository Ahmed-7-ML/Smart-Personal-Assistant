"""LLM Factory Design Pattern"""

from langchain_core.language_models import BaseChatModel
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from .config import Settings

def get_llm(settings: Settings) -> BaseChatModel:
    if settings.provider == 'groq':
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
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
