from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class ViolationType(Base):
    """
    Модель типа нарушения законодательства.
    
    Attributes:
        id: Уникальный идентификатор типа нарушения
        code: Уникальный код нарушения для машинной обработки
        name: Человекочитаемое название нарушения
        description: Подробное описание типа нарушения
        category: Категория нарушения (реклама, ПДн, конкуренция и т.д.)
        severity: Уровень серьезности нарушения (low, medium, high)
        is_active: Флаг активности типа нарушения
        created_at: Дата и время создания записи
        law_mappings: Связи с законодательными статьями
    """
    __tablename__ = "violation_types"
    
    id: int = Column(Integer, primary_key=True, index=True)
    code: str = Column(String(100), unique=True, nullable=False)
    name: str = Column(String(300), nullable=False)
    description: str | None = Column(Text)
    category: str | None = Column(String(100))
    severity: str | None = Column(String(50))
    is_active: bool = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    law_mappings = relationship("ViolationLawMapping", back_populates="violation_type")


class ViolationLawMapping(Base):
    """
    Модель связи между типом нарушения и статьей закона.
    
    Attributes:
        id: Уникальный идентификатор связи
        violation_type_id: Идентификатор типа нарушения
        article_id: Идентификатор статьи закона
        risk_description: Описание правовых рисков и санкций
        recommendation: Рекомендации по устранению нарушения
        common_scenarios: Типичные случаи данного нарушения
        exceptions: Исключения и особые случаи применения
        search_keywords: Ключевые слова для семантического поиска
        is_active: Флаг активности связи
        created_at: Дата и время создания записи
        violation_type: Связанный тип нарушения
        article: Связанная статья закона
    """
    __tablename__ = "violation_law_mappings"
    
    id: int = Column(Integer, primary_key=True, index=True)
    violation_type_id: int = Column(Integer, ForeignKey("violation_types.id"), nullable=False)
    article_id: int = Column(Integer, ForeignKey("articles.id"), nullable=False)
    risk_description: str | None = Column(Text)
    recommendation: str | None = Column(Text)
    common_scenarios: str | None = Column(Text)
    exceptions: str | None = Column(Text)
    search_keywords: list[str] | None = Column(JSON)
    is_active: bool = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    violation_type = relationship("ViolationType", back_populates="law_mappings")
    article = relationship("Article", back_populates="violations")