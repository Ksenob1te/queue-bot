from aiogram.types import Message
from src.redis_pool import *
from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.telegram.callback import RefreshQueueCallback, JoinQueueCallback, LeaveQueueCallback

from typing import Optional

queue_text = """
📋 <b>Current Queue</b>

{queue}

👥 Total: <b>{queue_size}</b> people
➡️ Type <b>Join</b> to get in line or <b>Leave</b> to step out.
"""

empty_queue_text = """
📋 <b>Current Queue</b>
The queue is currently empty. Type <b>Join</b> to get in line.
"""

person_model = "👤 {position}. <a href='{link}'>{name}</a>"

notification_text = """
👤 <b><a href='tg://user?id={a_user_id}'>{a_name}</a></b>, it's your turn!
"""
notification_next_text = """
<i> The next is <a href='tg://user?id={n_user_id}'>{n_name}</a>.</i>
"""


async def form_queue_text(message: Message, repos: RedisRepository) -> str:
    all_queue_items = await repos.get_whole_queue(message.chat.id)
    queue_users = ""
    for idx, user_id in enumerate(all_queue_items):
        user = await repos.get_user_by_id(user_id)
        if user:
            user_name = f'{user.get("first_name", "")} {user.get("last_name", "")}'.strip() or user.get("username") or "NoName"
            queue_users += person_model.format(position=idx + 1, link=f"tg://user?id={user_id}", name=user_name) + "\n"

    if not queue_users:
        result_text = empty_queue_text
    else:
        result_text = queue_text.format(queue=queue_users, queue_size=len(all_queue_items))
    return result_text

async def comparator_messages(message: Message, result_text: str) -> bool:
    if message.html_text.strip() != result_text.strip().replace("'", '"'):
        return False
    return True

async def update_queue_message(message: Message, repos: RedisRepository) -> Optional[Message]:
    queue_message_id = await repos.get_queue_msg_id(message.chat.id)
    if queue_message_id:
        try:
            result_text = await form_queue_text(message, repos)
            keyboard = InlineKeyboardBuilder()
            keyboard.button(text="→ Join", callback_data=JoinQueueCallback().pack())
            keyboard.button(text="← Leave", callback_data=LeaveQueueCallback().pack())
            keyboard.button(text="↻ Refresh", callback_data=RefreshQueueCallback().pack())
            keyboard.adjust(2)
            message = await message.chat.bot.edit_message_text(result_text, chat_id=message.chat.id,
                                                     message_id=await repos.get_queue_msg_id(message.chat.id),
                                                     reply_markup=keyboard.as_markup())
            return message
        except:
            return None
    return None


