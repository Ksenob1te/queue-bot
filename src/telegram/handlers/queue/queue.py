from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.telegram.callback import GetQueueCallback, RefreshQueueCallback, JoinQueueCallback, LeaveQueueCallback
from src.redis_pool import *

from .general import form_queue_text, comparator_messages

queue_router: Router = Router()

@queue_router.message(Command("queue"))
@queue_router.callback_query(GetQueueCallback.filter())
async def command_queue(call: CallbackQuery | Message):
    message = call.message if isinstance(call, CallbackQuery) else call
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        result_text = await form_queue_text(message, repos)
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="→ Join", callback_data=JoinQueueCallback().pack())
        keyboard.button(text="← Leave", callback_data=LeaveQueueCallback().pack())
        keyboard.button(text="↻ Refresh", callback_data=RefreshQueueCallback().pack())
        keyboard.adjust(2)
        result_message = await message.answer(text=result_text, reply_markup=keyboard.as_markup())
        await repos.set_queue_msg_id(result_message.chat.id, result_message.message_id)
    if isinstance(call, CallbackQuery):
        await call.answer()


@queue_router.callback_query(RefreshQueueCallback.filter())
async def refresh_queue(call: CallbackQuery):
    async with redis_client() as _redis:
        repos = RedisRepository(_redis)
        result_text = await form_queue_text(call.message, repos)
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="→ Join", callback_data=JoinQueueCallback().pack())
        keyboard.button(text="← Leave", callback_data=LeaveQueueCallback().pack())
        keyboard.button(text="↻ Refresh", callback_data=RefreshQueueCallback().pack())
        keyboard.adjust(2)
        if await comparator_messages(call.message, result_text):
            await call.answer("The queue is already up to date.")
            return
        await call.message.edit_text(text=result_text, reply_markup=keyboard.as_markup())
        await call.answer()

