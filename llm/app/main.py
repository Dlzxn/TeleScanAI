from fastapi import FastAPI

from app.services.gigachat_client import GigaChatService


app = FastAPI()
giga = GigaChatService()


@app.get("/test_llm")
def test_llm() -> dict[str, str]:
    """Проверка GigaChat."""

    prompt = "Кратко опиши основные принципы закона о рекламе (ФЗ-38)."
    response = giga.generate_response(prompt)

    return {"response": response}
