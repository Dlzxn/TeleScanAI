from openai import OpenAI

from app.core.config import settings


class GigaChatService:
    """
    Обёртка для работы с GigaChat API через Cloud.ru Foundation Models.
    
    Attributes:
        api_key: API ключ для аутентификации
        base_url: Базовый URL API
        model: Идентификатор модели GigaChat
        client: Клиент OpenAI для работы с API
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://foundation-models.api.cloud.ru/v1",
        model: str | None = None,
    ) -> None:
        """
        Инициализирует сервис GigaChat.

        Args:
            api_key: Токен Cloud.ru (если не указан, берётся из settings.API_KEY)
            base_url: URL Foundation Models API
            model: Модель GigaChat для использования
        """
        self.api_key: str = api_key or settings.API_KEY
        if not self.api_key:
            raise ValueError("Не найден API_KEY для GigaChat")

        self.base_url: str = base_url
        self.model: str = model or settings.MODEL
        self.client: OpenAI = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_response(
        self,
        prompt: str,
        system_message: str | None = None,
        max_tokens: int = 2500,
        temperature: float = 0.3,
        top_p: float = 0.9,
    ) -> str:
        """
        Выполняет обращение к модели GigaChat и возвращает текстовый ответ.

        Args:
            prompt: Текст запроса пользователя
            system_message: Системное сообщение для задания роли модели
            max_tokens: Лимит генерируемых токенов
            temperature: Степень случайности (0 — детерминированно)
            top_p: Параметр nucleus sampling

        Returns:
            Ответ модели (message.content)

        Raises:
            RuntimeError: В случае ошибки обращения к API
        """
        messages = []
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