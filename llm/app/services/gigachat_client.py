from __future__ import annotations

from openai import OpenAI
from app.config import settings


class GigaChatService:
    """
    Обёртка для работы с GigaChat API через Cloud.ru Foundation Models.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://foundation-models.api.cloud.ru/v1",
        model: str = "GigaChat/GigaChat-2-Max",
    ) -> None:
        """
        Args:
            api_key: токен Cloud.ru (если не указан, берётся из settings.API_KEY)
            base_url: URL Foundation Models API
            model: модель GigaChat
        """

        self.api_key: str = api_key or settings.API_KEY
        if not self.api_key:
            raise ValueError("Не найден API_KEY для GigaChat")

        self.base_url: str = base_url
        self.model: str = model
        self.client: OpenAI = OpenAI(api_key=self.api_key, base_url=self.base_url)


    def generate_response(
        self,
        prompt: str,
        *,
        system_message: str | None = None,
        max_tokens: int = 2500,
        temperature: float = 0.3,
        top_p: float = 0.9,
    ) -> str:
        """
        Выполняет обращение к модели GigaChat и возвращает текстовый ответ.

        Args:
            prompt: текст запроса пользователя
            system_message: (опц.) системное сообщение для задания роли модели
            max_tokens: лимит генерируемых токенов
            temperature: степень случайности (0 — детерминированно)
            top_p: параметр nucleus sampling

        Returns:
            str: ответ модели (message.content)
        """

        messages: list[dict[str, str]] = []
        if system_message:
            messages.append({"role": "system", "content": system_message})

        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
            )
            return response.choices[0].message.content.strip()
            
        except Exception as exc:
            raise RuntimeError(f"GigaChat API error: {exc}") from exc
