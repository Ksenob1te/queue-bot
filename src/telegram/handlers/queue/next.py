from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from src.redis_pool import *

from .general import update_queue_message
from .notify import notify
from src.telegram.callback import *

next_router: Router = Router()

@next_router.message(Command("next"))
async def command_next(message: Message):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        all_queue_items = await repos.get_whole_queue(message.chat.id)
        if not all_queue_items:
            await message.reply("Queue is empty.")
            return
        await repos.pop_user_from_queue(message.chat.id)
        await update_queue_message(message, repos)
        await notify(message, repos)
        await message.delete()

@next_router.callback_query(EndTurnCallback.filter())
async def end_turn(call: CallbackQuery, callback_data: EndTurnCallback):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        all_queue_items = await repos.get_whole_queue(call.message.chat.id)
        if not all_queue_items:
            await call.answer("Queue is empty.", show_alert=True)
            await call.message.delete()
            return
        if callback_data.user_id != all_queue_items[0]:
            await call.message.delete()
            return
        if callback_data.user_id != call.from_user.id:
            await call.answer("This button is not for you :)", show_alert=True)
            return
        await repos.pop_user_from_queue(call.message.chat.id)
        await update_queue_message(call.message, repos)
        await notify(call.message, repos)
        await call.answer("You have ended your turn.")
        await call.message.delete()