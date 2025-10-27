import aio_pika
from src.config.config import Config, load_config

conf = load_config()

async def send_message(message: str):
    # Подключаемся к RabbitMQ
    connection = await aio_pika.connect_robust(conf.rabbitmq.rabbitmq_url)
    async with connection:
        # Открываем канал
        channel = await connection.channel()

        # Гарантируем, что очередь существует
        queue = await channel.declare_queue(
            conf.rabbitmq.queue_name,
            durable=True
        )

        # Отправляем сообщение
        await channel.default_exchange.publish(
            aio_pika.Message(
                body=message.encode("utf-8"),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key=queue.name,
        )

        print(f"[x] Отправлено сообщение: {message}")