from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from src.redis_pool import *

from .general import update_queue_message
from .notify import notify
from src.telegram.callback import LeaveQueueCallback

leave_router: Router = Router()

@leave_router.message(Command("leave"))
async def command_leave(message: Message):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        is_top = False
        top_user = await repos.get_top_queue(message.chat.id)
        if top_user and message.from_user.id == top_user[0]:
            is_top = True
        removed_id = await repos.pop_user_from_queue(message.chat.id, message.from_user.id)
        if not removed_id:
            await message.reply("You are not in the queue.")
            return
        await update_queue_message(message, repos)
        if is_top:
            await notify(message, repos)
        await message.delete()

@leave_router.callback_query(LeaveQueueCallback.filter())
async def callback_leave(call: CallbackQuery):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        top_user = await repos.get_top_queue(call.message.chat.id)
        if top_user and call.from_user.id == top_user[0]:
            await call.answer('Please, press "✅ I’m Done!" button below', show_alert=True)
            return
        removed_id = await repos.pop_user_from_queue(call.message.chat.id, call.from_user.id)
        if not removed_id:
            await call.answer("You are not in the queue.", show_alert=True)
            return
        await update_queue_message(call.message, repos)
        await call.answer("You have left the queue.", show_alert=True)