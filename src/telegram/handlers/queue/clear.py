from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from src.redis_pool import *

from .general import update_queue_message
from .notify import notify
from src.telegram.callback import *

clear_router: Router = Router()


@clear_router.message(Command("clear"))
async def command_clear(message: Message):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        await repos.clear_queue(message.chat.id)
        await update_queue_message(message, repos)
        await message.reply("The queue has been cleared.")

