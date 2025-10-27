from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Law(Base):
    """
    Модель закона для хранения нормативных актов.
    
    Attributes:
        id: Уникальный идентификатор закона
        name: Полное официальное название закона
        short_name: Краткое название для использования в интерфейсах
        law_number: Номер закона в официальной нумерации (например, '38-ФЗ')
        description: Краткое описание содержания и целей закона
        category: Категория законодательства (реклама, персональные данные, конкуренция и т.д.)
        is_active: Флаг активности закона (неактивные законы не используются в анализе)
        created_at: Дата и время создания записи
        updated_at: Дата и время последнего обновления записи
        articles: Связанные статьи закона
        chapters: Связанные главы закона
    """
    __tablename__ = "laws"
    
    id: int = Column(Integer, primary_key=True, index=True)
    name: str = Column(String(500), nullable=False)
    short_name: str = Column(String(200), nullable=False)
    law_number: str | None = Column(String(100))
    description: str | None = Column(Text)
    category: str | None = Column(String(100))
    is_active: bool = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    articles = relationship("Article", back_populates="law", cascade="all, delete-orphan")
    chapters = relationship("Chapter", back_populates="law", cascade="all, delete-orphan")


class Chapter(Base):
    """
    Модель главы закона для организации структуры нормативного акта.
    
    Attributes:
        id: Уникальный идентификатор главы
        law_id: Идентификатор связанного закона
        number: Номер главы (римские или арабские цифры)
        title: Название главы
        description: Описание содержания главы
        order_index: Порядковый номер для сортировки глав
        law: Связанный закон
        articles: Связанные статьи, входящие в главу
    """
    __tablename__ = "chapters"
    
    id: int = Column(Integer, primary_key=True, index=True)
    law_id: int = Column(Integer, ForeignKey("laws.id"), nullable=False)
    number: str | None = Column(String(50))
    title: str | None = Column(String(500))
    description: str | None = Column(Text)
    order_index: int | None = Column(Integer)
    
    law = relationship("Law", back_populates="chapters")
    articles = relationship("Article", back_populates="chapter")


class Article(Base):
    """
    Модель статьи закона - основной единицы нормативного акта.
    
    Attributes:
        id: Уникальный идентификатор статьи
        law_id: Идентификатор связанного закона
        chapter_id: Идентификатор главы, к которой относится статья
        number: Номер статьи (может включать части и пункты)
        title: Название статьи
        full_text: Полный текст статьи
        summary: Краткое содержание статьи для RAG-системы
        keywords: Ключевые слова для семантического поиска
        enforcement_practice: Информация о практике применения статьи
        is_active: Флаг активности статьи
        order_index: Порядковый номер для сортировки статей
        created_at: Дата и время создания записи
        updated_at: Дата и времени последнего обновления записи
        law: Связанный закон
        chapter: Связанная глава
        violations: Связи с типами нарушений
    """
    __tablename__ = "articles"
    
    id: int = Column(Integer, primary_key=True, index=True)
    law_id: int = Column(Integer, ForeignKey("laws.id"), nullable=False)
    chapter_id: int | None = Column(Integer, ForeignKey("chapters.id"))
    number: str = Column(String(50), nullable=False)
    title: str | None = Column(String(500))
    full_text: str = Column(Text, nullable=False)
    summary: str | None = Column(Text)
    keywords: list[str] | None = Column(JSON)
    enforcement_practice: str | None = Column(Text)
    is_active: bool = Column(Boolean, default=True)
    order_index: int | None = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    law = relationship("Law", back_populates="articles")
    chapter = relationship("Chapter", back_populates="articles")
    violations = relationship("ViolationLawMapping", back_populates="article")