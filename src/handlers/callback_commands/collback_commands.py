from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state
from src.states.state import FSMDateSelection
from src.filters.valid_date import is_valid_date
from src.utils.telegram_parser import TelegramParser
from src.config.config import Config, load_config
from src.utils.rabbitmq import send_message


from datetime import datetime, timezone, timedelta


callback_commands_router = Router(name=__name__)


cnf = load_config()


@callback_commands_router.callback_query(F.data.in_(['specific_day']))
async def handler_specific_day(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FSMDateSelection.specific_day)
    await callback.message.delete()
    await callback.message.answer('Введите конкретный день в формате ГГГГ-ММ-ДД или ГГГГ/ММ/ДД:')
    await callback.answer()


# TODO: Провоерка на формат входнных данных по дате.
@callback_commands_router.message(StateFilter(FSMDateSelection.specific_day))
async def specific_day(message: Message, state: FSMContext):
    date_from = datetime.strptime(message.text, '%Y-%m-%d').replace(tzinfo=timezone.utc)
    date_to = date_from + timedelta(days=1) - timedelta(seconds=1)
    
    channel = await state.get_data()

    async with TelegramParser(cnf.telegram_bot.session_name, cnf.telegram_bot.api_id, cnf.telegram_bot.api_hash) as parser:
        messages = await parser.parse_messages_by_date_gethistory(channel=channel['channel'], date_from=date_from, date_to=date_to)
    
    print(messages)

    await message.answer('Начинаем парсинг немного подождите...')

    await state.clear()


@callback_commands_router.callback_query(F.data.in_(['date_range']))
async def handler_date_range(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer('Диапозон дат')
    await state.set_state(FSMDateSelection.date_range)
    await callback.message.delete()
    await callback.answer()

# TODO: Проверка на то что начальная дата меньше конечно, иначе сообщение о том, что веденные данные не верны
# '\d{4}(-|\/)\d{2}(-|\/)\d'
@callback_commands_router.message(StateFilter(FSMDaЧteSelection.date_range), F.text.regexp(r'\d{4}(-|\/)\d{2}(-|\/)\d'))
async def date_range(message: Message, state: FSMContext):
    data = message.text.split()

    date_from = datetime.strptime(data[0].strip(), '%Y-%m-%d').replace(tzinfo=timezone.utc)
    date_to = datetime.strptime(data[-1].strip(), '%Y-%m-%d').replace(tzinfo=timezone.utc) + timedelta(days=1)

    channel = await state.get_data()

    async with TelegramParser(cnf.telegram_bot.session_name, cnf.telegram_bot.api_id, cnf.telegram_bot.api_hash) as parser:
        messages: dict[str, list[str]] = await parser.parse_messages_by_date_gethistory(channel=channel['channel'], date_from=date_from, date_to=date_to)

    for date in messages.keys():
        for m in messages.get(date):
            await send_message(m)


    await message.answer('Начинаем парсинг ...')

    await state.clear()


@callback_commands_router.callback_query(F.data.in_(['from_date_to_present']))
async def handler_from_date_to_present(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer('С какой-то даты по настоящее время')
    await state.set_state(FSMDateSelection.from_date_to_present)
    await callback.message.delete()
    await callback.answer()


@callback_commands_router.message(StateFilter(FSMDateSelection.from_date_to_present))
async def from_date_to_present(message: Message, state: FSMContext):
    date_from = datetime.strptime(message.text, '%Y-%m-%d').replace(tzinfo=timezone.utc)
    date_to = None

    channel = await state.get_data()

    async with TelegramParser(cnf.telegram_bot.session_name, cnf.telegram_bot.api_id, cnf.telegram_bot.api_hash) as parser:
        messages = await parser.parse_messages_by_date_gethistory(channel=channel['channel'], date_from=date_from, date_to=date_to)    

    print(messages)

    await message.answer('Начинаем парсинг...')
    await state.clear()


@callback_commands_router.callback_query(F.data.in_(['all_messages']))
async def handler_all_messages(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer('Все сообщения')
    await state.set_state(FSMDateSelection.all_messages)
    await callback.message.delete()
    await callback.answer()


@callback_commands_router.message(StateFilter(FSMDateSelection.all_messages))
async def all_messages(message: Message, state: FSMContext):
    date_from = None
    date_to = None

    channel = await state.get_data()

    async with TelegramParser(cnf.telegram_bot.session_name, cnf.telegram_bot.api_id, cnf.telegram_bot.api_hash) as parser:
        messages = await parser.parse_messages_by_date_gethistory(channel=channel['channel'], date_from=date_from, date_to=date_to)
    
    print(message)

    await message.answer('Начинаем парсинг...')
    await state.clear()


@callback_commands_router.message(StateFilter(FSMDateSelection.specific_day, FSMDateSelection.date_range, FSMDateSelection.from_date_to_present))
async def template_date(message: Message):
    await message.answer('Вы отправили не дату.\nФормат даты: ГГГГ-ММ-ДД')