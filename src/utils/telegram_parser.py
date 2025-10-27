import logging

from datetime import datetime, timezone
from telethon import TelegramClient, errors
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import ImportChatInviteRequest, GetHistoryRequest

from src.config.config import load_config


cnf = load_config()


logging.basicConfig(
    format='%(asctime)s | %(levelname)s | %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramParser:
    def __init__(self, session_name: str, api_id: int, api_hash: str):
        self.session_name = session_name
        self.api_id = api_id
        self.api_hash = api_hash
        self.client = TelegramClient(session_name, api_id, api_hash)

    async def __aenter__(self):
        await self.client.start(cnf.telegram_bot.token)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.disconnect()

    async def join_public_channel(self, channel_username: str):
        try:
            await self.client(JoinChannelRequest(channel_username))
            logger.info(f"Подписались на открытый канал: {channel_username}")
        except errors.UserAlreadyParticipantError:
            logger.info(f"Уже подписаны на канал: {channel_username}")
        except Exception as e:
            logger.error(f"Ошибка при подписке на канал: {e}")

    async def join_private_channel(self, invite_link: str):
        try:
            hash_part = invite_link.split('/')[-1]
            await self.client(ImportChatInviteRequest(hash_part))
            logger.info('Успешно присоединились к закрытому каналу через приглашение')
        except errors.UserAlreadyParticipantError:
            logger.info("Уже являемся участником закрытого канала")
        except Exception as e:
            logger.error(f"Ошибка при вступлении в закрытый канал: {e}")

    async def is_user_participant(self, channel):
        try:
            participants = await self.client.get_participants(channel, limit=1)
            return len(participants) > 0
        except Exception as e:
            logger.warning(f"Не удалось проверить подписку на канал: {e}")
            return False

    async def get_channel_entity(self, url: str):
        if "joinchat" in url:
            logger.debug("Обработка закрытого канала")
            await self.join_private_channel(url)
        else:
            logger.debug("Обработка открытого канала")
            channel = await self.client.get_entity(url)
            if not await self.is_user_participant(channel):
                logger.info("Не подписаны, пробуем подписаться...")
                await self.join_public_channel(url)
            return await self.client.get_entity(url)

    async def parse_messages_by_date_gethistory(
                                                self,
                                                channel,
                                                date_from: datetime | None = None,
                                                date_to: datetime | None = None,
                                                limit_per_request: int = 100
                                            ) -> dict[str, list[str]]:
        """
        Парсит сообщения между датами с помощью GetHistoryRequest.
        Если date_from=None — с начала.
        Если date_to=None — до конца.
        """
        data = {}
        offset_id = 0

        input_peer = await self.client.get_input_entity(channel)

        df = date_from or datetime.date(2013, 8, 14).replace(tzinfo=timezone.utc)
        dt = date_to or datetime.now().date().replace(tzinfo=timezone)

        logger.info(f"Начинаем парсинг с {df.date()} по {dt.date()} через GetHistoryRequest...")

        while True:
            history = await self.client(GetHistoryRequest(
                peer=input_peer,
                offset_id=offset_id,
                offset_date=None,
                add_offset=0,
                limit=limit_per_request,
                max_id=0,
                min_id=0,
                hash=0
            ))

            if not history.messages:
                break

            for message in history.messages:
                msg_date = message.date

                if msg_date < df:
                    logger.info("Достигли начала нужного диапазона.")
                    return data

                if df <= msg_date <= dt and getattr(message, 'message', None):
                    date_str = msg_date.strftime('%Y-%m-%d')
                    data.setdefault(date_str, []).append(message.message.strip())

            offset_id = history.messages[-1].id

        return data