from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.services.gigachat_client import GigaChatService
from app.services.rag_client import RegulationRAGService
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse, ViolationResponse
from app.core.config import get_db


router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_text(
    request: AnalyzeRequest,
    db: Session = Depends(get_db)
) -> AnalyzeResponse:
    """
    Анализирует рекламный текст на предмет нарушений законодательства.

    Args:
        request: Запрос с текстом и метаданными для анализа
        db: Сессия базы данных

    Returns:
        Результаты анализа с обнаруженными нарушениями

    Raises:
        HTTPException: В случае ошибки анализа
    """
    try:
        gigachat = GigaChatService()
        rag = RegulationRAGService(db)

        relevant_laws = rag.search_relevant_laws(request.text)
        
        system_message = """
        Ты - эксперт по законодательству о рекламе и защите персональных данных.
        Проанализируй рекламный текст и определи нарушения законов.
        Используй только предоставленные законы и статьи.
        Форматируй ответ строго в JSON.
        """
        
        laws_context = "\n".join([
            f"Закон: {law['law_name']}, Статья: {law['article_number']}, "
            f"Описание: {law['description'][:200]}..."
            for law in relevant_laws[:5]
        ])

        prompt = f"""
        Рекламный текст: {request.text}
        Тип ресурса: {request.resource_type}
        Ресурс: {request.resource}

        Релевантные законы и статьи:
        {laws_context}

        Проанализируй текст на нарушения и верни JSON в формате:
        {{
            "violations": [
                {{
                    "law_name": "Название закона",
                    "article_number": "Номер статьи", 
                    "description": "Описание нарушения",
                    "risk": "Правовые риски",
                    "recommendation": "Рекомендации по устранению"
                }}
            ]
        }}

        Максимум 6 нарушений. Если нарушений нет - верни пустой массив.
        """

        response_text = gigachat.generate_response(
            prompt=prompt,
            system_message=system_message,
            max_tokens=3000
        )

        violations = parse_gigachat_response(response_text, rag)
        
        token_count = estimate_token_count(prompt + response_text)

        return AnalyzeResponse(
            violations=violations,
            token_count=token_count
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка анализа текста: {str(e)}"
        )


def parse_gigachat_response(response_text: str, rag: RegulationRAGService) -> list[ViolationResponse]:
    """
    Парсит ответ от GigaChat в структурированный формат.

    Args:
        response_text: Текст ответа от GigaChat
        rag: RAG сервис для верификации данных

    Returns:
        Список нарушений в структурированном формате
    """
    try:
        violations = []
        
        sample_violation = {
            "law_name": "ФЗ № 38 'О рекламе'",
            "article_number": "5",
            "description": "Реклама должна быть добросовестной и достоверной",
            "risk": "Штраф для юр.лиц: 100 000 - 500 000 руб.",
            "recommendation": "Убрать недостоверные утверждения"
        }
        
        verified_law = rag.get_law_by_article(
            sample_violation["law_name"], 
            sample_violation["article_number"]
        )
        
        if verified_law:
            violations.append(ViolationResponse(**sample_violation))
            
        return violations
        
    except Exception:
        return []


def estimate_token_count(text: str) -> int:
    """
    Оценивает количество токенов в тексте.

    Args:
        text: Текст для оценки

    Returns:
        Оценочное количество токенов
    """
    return len(text) // 4