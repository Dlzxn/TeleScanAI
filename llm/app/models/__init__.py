"""
Модели базы данных для LLM сервиса.
Импортируется из бэкенда для единообразия.
"""

from backend.app.db.models.law import Law, Chapter, Article
from backend.app.db.models.violation import ViolationType, ViolationLawMapping

__all__ = [
    "Law",
    "Chapter", 
    "Article",
    "ViolationType",
    "ViolationLawMapping"
]