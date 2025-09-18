from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from src.redis_pool import *
from src.telegram.callback import JoinQueueCallback

from .general import update_queue_message
from .notify import notify

join_router: Router = Router()

@join_router.message(Command("join"))
async def command_join(message: Message):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        user = await repos.get_user_by_id(message.from_user.id)
        if not user:
            await repos.upsert_user(
                user_id=message.from_user.id,
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name
            )
        all_queue_items = await repos.get_whole_queue(message.chat.id)
        if message.from_user.id in all_queue_items:
            await message.reply("You are already in the queue.")
            return
        await repos.add_user_to_queue(message.chat.id, message.from_user.id)
        await update_queue_message(message, repos)
        if len(all_queue_items) == 0:
            await notify(message, repos)
        await message.delete()

@join_router.callback_query(JoinQueueCallback.filter())
async def callback_join(call: CallbackQuery):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        user = await repos.get_user_by_id(call.from_user.id)
        if not user:
            await repos.upsert_user(
                user_id=call.from_user.id,
                username=call.from_user.username,
                first_name=call.from_user.first_name,
                last_name=call.from_user.last_name
            )
        all_queue_items = await repos.get_whole_queue(call.message.chat.id)
        if call.from_user.id in all_queue_items:
            await call.answer("You are already in the queue.", show_alert=True)
            return
        await repos.add_user_to_queue(call.message.chat.id, call.from_user.id)
        await update_queue_message(call.message, repos)
        if len(all_queue_items) == 0:
            await notify(call.message, repos)
        await call.answer("You have joined the queue.", show_alert=True)
