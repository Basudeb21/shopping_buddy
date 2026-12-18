# app\config\settings.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # LLM Configuration
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "qwen3.5:4b"
    LLM_TEMPERATURE: float = 0.0
    LLM_REASONING: bool = False
    LLM_STREAMING: bool = True

    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Application Configuration
    APP_NAME: str = "AI Price Comparison Agent"
    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )


settings = Settings()
