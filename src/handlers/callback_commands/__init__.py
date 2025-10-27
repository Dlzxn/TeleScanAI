from aiogram import Router
from src.handlers.callback_commands.collback_commands import callback_commands_router


callback_commands_main_router = Router(name=__name__)


callback_commands_main_router.include_router(
    callback_commands_router
)