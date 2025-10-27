from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


button_current_day = InlineKeyboardButton(text='Конкретный день', callback_data='specific_day')
button_date_range = InlineKeyboardButton(text='Диапозон дат', callback_data='date_range')
button_from_date_to_present = InlineKeyboardButton(text='С даты по настоящее время', callback_data='from_date_to_present')
button_all_messages = InlineKeyboardButton(text='Все сообщения', callback_data='all_messages')


keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [button_current_day],
        [button_date_range],
        [button_from_date_to_present],
        [button_all_messages]
    ]
)