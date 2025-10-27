from sqlalchemy.orm import Session
import aiohttp

from app.schemas.prediction import Violation
from app.core.config import settings


class PredictionService:
    """
    Сервис для анализа рекламных текстов на нарушения законодательства.
    
    Attributes:
        db: Сессия базы данных для работы с законодательством
    """
    
    def __init__(self, db: Session) -> None:
        """
        Инициализирует сервис предсказаний.
        
        Args:
            db: Сессия базы данных SQLAlchemy
        """
        self.db = db

    async def analyze_text(self, text: str, resource_type: str, resource: str) -> list[Violation]:
        """
        Анализирует текст на предмет нарушений законодательства.
        
        Args:
            text: Рекламный текст для анализа
            resource_type: Тип ресурса (Свой/Чужой)
            resource: Описание ресурса или площадки
            
        Returns:
            Список обнаруженных нарушений
            
        Raises:
            Exception: В случае ошибки обращения к LLM сервису
        """
        async with aiohttp.ClientSession() as session:
            payload = {
                "text": text,
                "resource_type": resource_type,
                "resource": resource
            }
            
            async with session.post(
                f"http://{settings.LLM_HOST}:{settings.LLM_PORT}/analyze",
                json=payload,
                timeout=30
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return [Violation(**violation) for violation in data.get("violations", [])]
                else:
                    raise Exception(f"LLM service error: {response.status}")

    async def analyze_text_for_xlsx(self, text: str, resource_type: str, resource: str) -> dict:
        """
        Анализирует текст и возвращает структурированные данные для XLSX отчета.
        
        Args:
            text: Рекламный текст для анализа
            resource_type: Тип ресурса (Свой/Чужой)
            resource: Описание ресурса или площадки
            
        Returns:
            Словарь с результатами анализа, подготовленными для XLSX отчета
        """
        violations = await self.analyze_text(text, resource_type, resource)
        
        if violations:
            return {
                "text": text,
                "resource_type": resource_type,
                "resource": resource,
                "has_violation": "Да",
                "violations": violations
            }
        else:
            return {
                "text": text,
                "resource_type": resource_type,
                "resource": resource,
                "has_violation": "Нет",
                "violations": []
            }