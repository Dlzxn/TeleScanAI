from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class LawUpdateHistory(Base):
    """
    Модель истории изменений законодательства.
    
    Attributes:
        id: Уникальный идентификатор записи истории
        law_id: Идентификатор измененного закона
        article_id: Идентификатор измененной статьи (если применимо)
        change_description: Описание внесенных изменений
        version: Версия законодательства после изменений
        effective_date: Дата вступления изменений в силу
        created_at: Дата и время создания записи
        law: Связанный закон
        article: Связанная статья
    """
    __tablename__ = "law_update_history"
    
    id: int = Column(Integer, primary_key=True, index=True)
    law_id: int = Column(Integer, ForeignKey("laws.id"), nullable=False)
    article_id: int | None = Column(Integer, ForeignKey("articles.id"))
    change_description: str | None = Column(Text)
    version: str | None = Column(String(50))
    effective_date = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    law = relationship("Law")
    article = relationship("Article")


class AnalysisLog(Base):
    """
    Модель лога анализа рекламных материалов.
    
    Attributes:
        id: Уникальный идентификатор записи лога
        input_text: Анализируемый рекламный текст
        resource_type: Тип ресурса (свой/чужой)
        resource: Описание ресурса/площадки
        detected_violations: Список обнаруженных нарушений в формате JSON
        response_data: Полные данные ответа в формате JSON
        token_count: Количество использованных токенов
        processing_time: Время обработки запроса в миллисекундах
        llm_model: Использованная модель ИИ
        created_at: Дата и время создания записи
    """
    __tablename__ = "analysis_logs"
    
    id: int = Column(Integer, primary_key=True, index=True)
    input_text: str = Column(Text, nullable=False)
    resource_type: str | None = Column(String(100))
    resource: str | None = Column(String(255))
    detected_violations: list[str] | None = Column(JSON)
    response_data: dict | None = Column(JSON)
    token_count: int = Column(Integer, default=0)
    processing_time: int | None = Column(Integer)
    llm_model: str | None = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())