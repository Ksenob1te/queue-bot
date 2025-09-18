from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.redis_pool import *
from src.telegram.callback import EndTurnCallback

from .general import notification_text, notification_next_text

async def notify(message: Message, repos: RedisRepository):
    all_queue_items = await repos.get_top_queue(message.chat.id, 2)
    active_user = await repos.get_user_by_id(all_queue_items[0]) if all_queue_items else None
    if not active_user:
        await message.answer("🎉 The queue has ended — everyone’s gone!")
        return
    active_user_name = f'{active_user.get("first_name", "")} {active_user.get("last_name", "")}'.strip() or active_user.get("username") or "NoName"
    active_text = notification_text.format(
        a_user_id=active_user.get("user_id"),
        a_name=active_user_name
    )
    next_user = await repos.get_user_by_id(all_queue_items[1]) if len(all_queue_items) > 1 else None
    if not next_user:
        next_text = ""
    else:
        next_user_name = f'{next_user.get("first_name", "")} {next_user.get("last_name", "")}'.strip() or next_user.get("username") or "NoName"
        next_text = notification_next_text.format(
            n_user_id=next_user.get("user_id"),
            n_name=next_user_name
        )

    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ I’m Done!", callback_data=EndTurnCallback(user_id=active_user.get("user_id")).pack())

    await message.chat.bot.send_message(
        chat_id=message.chat.id,
        text=active_text + next_text,
        reply_markup=keyboard.as_markup()
    )