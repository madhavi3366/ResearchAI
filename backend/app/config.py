from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ResearchAI"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./researchai.db"
    openai_api_key: str | None = None
    tavily_api_key: str | None = None
    researchai_demo_mode: bool = False
    openai_model: str = "gpt-4o-mini"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
