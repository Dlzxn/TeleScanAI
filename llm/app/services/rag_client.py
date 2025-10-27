from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.core.config import get_db
from app.models.law import Law, Article, ViolationType, ViolationLawMapping


class RegulationRAGService:
    """
    Сервис для семантического поиска релевантных законов и статей с использованием SQLAlchemy ORM.
    
    Attributes:
        db: Сессия базы данных SQLAlchemy
    """

    def __init__(self, db: Session) -> None:
        """
        Инициализирует RAG сервис с сессией базы данных.

        Args:
            db: Сессия SQLAlchemy для работы с базой данных
        """
        self.db = db

    def search_relevant_laws(self, text: str, limit: int = 10) -> list[dict]:
        """
        Ищет релевантные законы и статьи для анализируемого текста.

        Args:
            text: Анализируемый рекламный текст
            limit: Максимальное количество возвращаемых результатов

        Returns:
            Список словарей с релевантными законами и статьями
        """
        keywords = self._extract_keywords(text)
        
        search_conditions = []
        
        if keywords:
            search_conditions.append(
                Article.keywords.contains(keywords)
            )
        
        for keyword in keywords:
            search_conditions.append(
                Article.full_text.ilike(f"%{keyword}%")
            )
            search_conditions.append(
                Article.title.ilike(f"%{keyword}%") if Article.title else False
            )

        combined_condition = or_(*search_conditions) if search_conditions else True

        results = self.db.query(
            Law.short_name.label("law_name"),
            Article.number.label("article_number"),
            Article.title.label("article_title"),
            Article.full_text.label("description"),
            ViolationLawMapping.risk_description.label("risk"),
            ViolationLawMapping.recommendation.label("recommendation")
        ).join(
            Article, Law.id == Article.law_id
        ).outerjoin(
            ViolationLawMapping, Article.id == ViolationLawMapping.article_id
        ).filter(
            and_(
                Law.is_active == True,
                Article.is_active == True,
                combined_condition
            )
        ).limit(limit).all()

        return [
            {
                "law_name": result.law_name,
                "article_number": result.article_number,
                "article_title": result.article_title or "",
                "description": result.description,
                "risk": result.risk or "",
                "recommendation": result.recommendation or ""
            }
            for result in results
        ]

    def search_by_violation_codes(self, violation_codes: list[str]) -> list[dict]:
        """
        Ищет законы и статьи по кодам нарушений.

        Args:
            violation_codes: Список кодов нарушений

        Returns:
            Список словарей с релевантными законами и статьями
        """
        results = self.db.query(
            Law.short_name.label("law_name"),
            Article.number.label("article_number"),
            Article.title.label("article_title"),
            Article.full_text.label("description"),
            ViolationLawMapping.risk_description.label("risk"),
            ViolationLawMapping.recommendation.label("recommendation"),
            ViolationType.name.label("violation_name")
        ).join(
            Article, Law.id == Article.law_id
        ).join(
            ViolationLawMapping, Article.id == ViolationLawMapping.article_id
        ).join(
            ViolationType, ViolationLawMapping.violation_type_id == ViolationType.id
        ).filter(
            and_(
                Law.is_active == True,
                Article.is_active == True,
                ViolationLawMapping.is_active == True,
                ViolationType.is_active == True,
                ViolationType.code.in_(violation_codes)
            )
        ).all()

        return [
            {
                "law_name": result.law_name,
                "article_number": result.article_number,
                "article_title": result.article_title or "",
                "description": result.description,
                "risk": result.risk or "",
                "recommendation": result.recommendation or "",
                "violation_name": result.violation_name
            }
            for result in results
        ]

    def get_all_violation_types(self) -> list[dict]:
        """
        Возвращает все доступные типы нарушений.

        Returns:
            Список типов нарушений с кодами и описаниями
        """
        violation_types = self.db.query(ViolationType).filter(
            ViolationType.is_active == True
        ).order_by(
            ViolationType.severity.desc(),
            ViolationType.name
        ).all()

        return [
            {
                "code": vt.code,
                "name": vt.name,
                "description": vt.description or "",
                "severity": vt.severity or "medium",
                "category": vt.category or ""
            }
            for vt in violation_types
        ]

    def _extract_keywords(self, text: str) -> list[str]:
        """
        Извлекает ключевые слова из текста для поиска.

        Args:
            text: Текст для анализа

        Returns:
            Список ключевых слов
        """
        words = text.lower().split()
      
        stop_words = {
            "и", "в", "на", "с", "по", "для", "о", "от", "до", "не", 
            "из", "за", "к", "у", "же", "бы", "во", "со", "то", "это",
            "что", "как", "так", "вот", "или", "но", "да", "нет", "если"
        }
        keywords = [
            word.strip('.,!?;:"()[]') 
            for word in words 
            if len(word.strip('.,!?;:"()[]')) > 3 
            and word.strip('.,!?;:"()[]') not in stop_words
        ]
        return list(set(keywords))[:15]  

    def get_law_by_article(self, law_name: str, article_number: str) -> dict | None:
        """
        Находит конкретный закон и статью по названию и номеру.

        Args:
            law_name: Название закона
            article_number: Номер статьи

        Returns:
            Словарь с информацией о законе и статье или None если не найдено
        """
        result = self.db.query(
            Law.short_name.label("law_name"),
            Article.number.label("article_number"),
            Article.title.label("article_title"),
            Article.full_text.label("description")
        ).join(
            Article, Law.id == Article.law_id
        ).filter(
            and_(
                Law.short_name == law_name,
                Article.number == article_number,
                Law.is_active == True,
                Article.is_active == True
            )
        ).first()

        if result:
            return {
                "law_name": result.law_name,
                "article_number": result.article_number,
                "article_title": result.article_title or "",
                "description": result.description
            }
        return None