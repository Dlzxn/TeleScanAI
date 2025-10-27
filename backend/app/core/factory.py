from fastapi import FastAPI


from app.routes import (
    health,
    predict
)

 
def create_app() -> FastAPI:
    """
    Фабричная функция для создания приложения FastAPI.
    """

    app = FastAPI()
    
    # Регистрация роутеров
    app.include_router(health.router)
    app.include_router(predict.router)

    return app