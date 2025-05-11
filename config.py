# config.py
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
from functools import lru_cache

class Settings(BaseSettings):
    DIFY_API_KEY: str = "app-PEMCJgf4imsU1ejZHDett0pa" # Default to a placeholder
    DIFY_API_BASE_URL: AnyHttpUrl = "https://api.dify.ai/v1"
    LOG_LEVEL: str = "INFO"
    CORS_ALLOWED_ORIGINS: List[str] = ["*"]
    HTTP_TIMEOUT: float = 60.0
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_TITLE: str = "Dify RAG API Proxy"
    APP_DESCRIPTION: str = "A FastAPI proxy to interact with the Dify.ai chat-messages API."
    APP_VERSION: str = "1.0.0"

    # This tells Pydantic to load .env files
    # and that environment variable names are expected to match field names.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        extra='ignore' # Ignore extra fields from .env if any
    )

# Create a single instance of the settings to be imported by other modules
settings = Settings()

# You can optionally add a small check here for critical settings if run directly
if __name__ == "__main__":
    print("Configuration Loaded:")
    print(f"  DIFY_API_KEY: {'Set' if settings.DIFY_API_KEY != 'YOUR_DIFY_API_KEY_HERE' and settings.DIFY_API_KEY else 'NOT SET or placeholder'}")
    print(f"  DIFY_API_BASE_URL: {settings.DIFY_API_BASE_URL}")
    print(f"  LOG_LEVEL: {settings.LOG_LEVEL}")
    print(f"  APP_HOST: {settings.APP_HOST}")
    print(f"  APP_PORT: {settings.APP_PORT}")