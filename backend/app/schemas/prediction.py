from pydantic import BaseModel


class Violation(BaseModel):
    """
    Модель нарушения законодательства.
    
    Attributes:
        law_name: Наименование закона
        article_number: Номер статьи закона
        description: Описание нарушения или выдержка из закона
        risk: Правовые риски и возможные санкции
        recommendation: Рекомендации по устранению нарушения
    """
    law_name: str
    article_number: str
    description: str
    risk: str
    recommendation: str


class PredictionRequest(BaseModel):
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


class PredictionResponse(BaseModel):
    """
    Модель ответа с результатами анализа.
    
    Attributes:
        results: Список обнаруженных нарушений
    """
    results: list[Violation]


class XLSXAnalysisRow(BaseModel):
    """
    Модель строки для XLSX отчета.
    
    Attributes:
        text: Анализируемый рекламный текст
        resource_type: Тип ресурса (Свой/Чужой)
        resource: Описание ресурса или площадки
        has_violation: Наличие нарушения (Да/Нет/Потенциальное нарушение)
        law_name: Наименование закона
        article_number: Номер статьи закона
        article_title: Название статьи
        description: Описание нарушения или выдержка из закона
        risk: Правовые риски и возможные санкции
        recommendation: Рекомендации по устранению нарушения
    """
    text: str
    resource_type: str
    resource: str
    has_violation: str
    law_name: str
    article_number: str
    article_title: str
    description: str
    risk: str
    recommendation: str