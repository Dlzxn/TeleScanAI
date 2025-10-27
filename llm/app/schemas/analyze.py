from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    """
    Модель запроса на анализ текста.
    
    Attributes:
        text: Рекламный текст для анализа
        resource_type: Тип ресурса (Свой/Чужой)
        resource: Описание ресурса или площадки
    """
    text: str
    resource_type: str
    resource: str


class ViolationResponse(BaseModel):
    """
    Модель ответа с информацией о нарушении.
    
    Attributes:
        law_name: Наименование закона
        article_number: Номер статьи
        description: Описание нарушения
        risk: Правовые риски
        recommendation: Рекомендации по устранению
    """
    law_name: str
    article_number: str
    description: str
    risk: str
    recommendation: str


class AnalyzeResponse(BaseModel):
    """
    Модель ответа с результатами анализа.
    
    Attributes:
        violations: Список обнаруженных нарушений
        token_count: Количество использованных токенов (оценочное)
    """
    violations: list[ViolationResponse]
    token_count: int