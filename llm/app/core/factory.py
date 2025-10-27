from fastapi import FastAPI


from app.routes import (
    analyze
)

 
def create_app() -> FastAPI:
    """
    Фабричная функция для создания приложения FastAPI.
    """

    app = FastAPI()
    
    # Регистрация роутеров
    app.include_router(analyze.router)

    return app