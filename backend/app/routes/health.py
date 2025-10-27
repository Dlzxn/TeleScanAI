from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.session import get_db


router = APIRouter()


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict:
    """
    Эндпоинт для проверки статуса приложения и подключения к базе данных.

    Returns:
        Словарь с статусом приложения и подключения к БД:
        - status: общий статус приложения
        - database: статус подключения к базе данных
        - timestamp: временная метка проверки
    """
    
    db_status = "ok"
    
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "database": db_status,
        "timestamp": datetime.now().isoformat() 
    }