import os

from dotenv import load_dotenv
from dataclasses import dataclass


load_dotenv()


@dataclass
class TelegramBot:
    token: str
    api_id: str
    api_hash: str
    session_name: str


@dataclass
class RabbitMQ:
    rabbitmq_url: str
    queue_name: str

@dataclass
class Config:
    telegram_bot: TelegramBot
    rabbitmq : RabbitMQ


def load_config() -> Config:

    telegram_bot = TelegramBot(
        token=os.getenv('TOKEN'),
        api_id=os.getenv('API_ID'),
        api_hash=os.getenv('API_HASH'),
        session_name=os.getenv('SESSION_NAME')
    )

    rabbitmq = RabbitMQ(
        rabbitmq_url=os.getenv('RABBITMQ_URL'),
        queue_name=os.getenv('QUEUE_NAME')
    )

    return Config(
        telegram_bot=telegram_bot,
        rabbitmq=rabbitmq
        )