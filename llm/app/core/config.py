from pydantic import Field
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class Settings(BaseSettings):
    """
    Конфигурация LLM сервиса.
    
    Attributes:
        LLM_HOST: Хост для запуска LLM сервиса
        LLM_PORT: Порт для запуска LLM сервиса
        API_KEY: API ключ для GigaChat
        MODEL: Модель GigaChat для использования
        BACKEND_HOST: Хост основного бэкенда
        BACKEND_PORT: Порт основного бэкенда
        DB_HOST: Хост базы данных
        DB_PORT: Порт базы данных  
        DB_USER: Пользователь базы данных
        DB_PASSWORD: Пароль базы данных
        DB_NAME: Название базы данных
    """
    
    # LLM 
    LLM_HOST: str = Field(default="0.0.0.0")
    LLM_PORT: int = Field(default=8000)
    API_KEY: str = Field(default="")
    MODEL: str = Field(default="GigaChat/GigaChat-2-Max")
    
    # Backend
    BACKEND_HOST: str = Field(default="backend")
    BACKEND_PORT: int = Field(default=8000)
    
    # DB
    DB_HOST: str = Field(default="db")
    DB_PORT: int = Field(default=5432)
    DB_USER: str = Field(default="postgres")
    DB_PASSWORD: str = Field(default="postgres")
    DB_NAME: str = Field(default="lawad_db")

    @property
    def database_url(self) -> str:
        """URL для подключения к базе данных."""
        return (
            f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)

def get_db():
    """
    Зависимость для получения сессии базы данных.
    
    Yields:
        Сессия SQLAlchemy для работы с БД
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()