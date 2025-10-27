from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
import pandas as pd

import io

from app.db.session import get_db
from app.schemas.prediction import PredictionRequest, PredictionResponse, XLSXAnalysisRow
from app.services.prediction_service import PredictionService
from app.services.xlsx_report_builder import XLSXReportBuilder


router = APIRouter()


@router.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest, db: Session = Depends(get_db)) -> PredictionResponse:
    """
    Анализирует одиночный рекламный текст на нарушения законодательства.
    
    Args:
        request: Запрос с текстом и метаданными для анализа
        db: Сессия базы данных
        
    Returns:
        Результаты анализа с обнаруженными нарушениями
        
    Raises:
        HTTPException: В случае ошибки анализа текста
    """
    try:
        prediction_service = PredictionService(db)
        results = await prediction_service.analyze_text(
            text=request.text,
            resource_type=request.resource_type,
            resource=request.resource
        )
        return PredictionResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {str(e)}")


@router.post("/predict-xlsx")
async def predict_with_xlsx(file: bytes, db: Session = Depends(get_db)) -> Response:
    """
    Анализирует рекламные тексты из XLSX файла и возвращает отчет с результатами.
    
    Args:
        file: XLSX файл с рекламными текстами для анализа
        db: Сессия базы данных
        
    Returns:
        XLSX файл с детальными результатами анализа
        
    Raises:
        HTTPException: В случае ошибок валидации файла или анализа
    """
    try:
        df = pd.read_excel(io.BytesIO(file))
        
        required_columns = ['text', 'resource_type', 'resource']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(status_code=400, detail=f"Отсутствуют колонки: {missing_columns}")

        prediction_service = PredictionService(db)
        analysis_rows = []

        for _, row in df.iterrows():
            try:
                result = await prediction_service.analyze_text_for_xlsx(
                    text=row['text'],
                    resource_type=row['resource_type'],
                    resource=row['resource']
                )

                if result["violations"]:
                    for violation in result["violations"]:
                        analysis_rows.append(XLSXAnalysisRow(
                            text=result["text"],
                            resource_type=result["resource_type"],
                            resource=result["resource"],
                            has_violation=result["has_violation"],
                            law_name=violation.law_name,
                            article_number=violation.article_number,
                            article_title="",
                            description=violation.description,
                            risk=violation.risk,
                            recommendation=violation.recommendation
                        ))
                else:
                    analysis_rows.append(XLSXAnalysisRow(
                        text=result["text"],
                        resource_type=result["resource_type"],
                        resource=result["resource"],
                        has_violation=result["has_violation"],
                        law_name="",
                        article_number="",
                        article_title="",
                        description="Нарушений не обнаружено",
                        risk="",
                        recommendation=""
                    ))

            except Exception as e:
                analysis_rows.append(XLSXAnalysisRow(
                    text=row['text'],
                    resource_type=row['resource_type'],
                    resource=row['resource'],
                    has_violation="Ошибка",
                    law_name="",
                    article_number="",
                    article_title="",
                    description=f"Ошибка анализа: {str(e)}",
                    risk="",
                    recommendation=""
                ))

        report_builder = XLSXReportBuilder()
        file_content = report_builder.build_report(analysis_rows)

        return Response(
            content=file_content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=analysis_results.xlsx"}
        )

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="Файл пуст")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка обработки файла: {str(e)}")