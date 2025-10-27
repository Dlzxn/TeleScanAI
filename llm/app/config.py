import os

from pydantic import Field
from pydantic_settings import BaseSettings
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    # LLM
    LLM_HOST: str = Field(default="0.0.0.0")
    LLM_PORT: int = Field(default=8000)
    API_KEY: str
    MODEL: str = Field(default="gigachat")

    # DB
    DB_HOST: str
    DB_PORT: int = Field(default=5432)
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


# --- DATABASE ENGINE ---
DB_URL = (
    f"postgresql+psycopg://{settings.DB_USER}:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
)

engine = create_engine(DB_URL, pool_pre_ping=True, future=True)


# --- SESSION FACTORY ---
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()