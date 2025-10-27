from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Backend
    BACKEND_HOST: str = Field(default="backend")
    BACKEND_PORT: int = Field(default=8000)

    # LLM
    LLM_HOST: str = Field(default="llm")
    LLM_PORT: int = Field(default=8001)
    API_KEY: str = Field(default="")
    MODEL: str = Field(default="gigachat")

    # Telegram
    TG_HOST: str = Field(default="tg")
    TG_PORT: int = Field(default=8002)

    # DB
    DB_HOST: str = Field(default="db")
    DB_PORT: int = Field(default=5432)
    DB_USER: str = Field(default="postgres")
    DB_PASSWORD: str = Field(default="postgres")
    DB_NAME: str = Field(default="lawad_db")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()