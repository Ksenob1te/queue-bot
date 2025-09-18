from aiogram import Router
from aiogram.types import Message

from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import CommandStart
from ..callback import *

default_router = Router()


start_text = """
👋 Welcome to the Queue Bot!
Need to organize people without standing in line? I’ve got you covered.

📌 How it works:
1. Use <b>/queue</b> to see moderate your queue with menu.

<i>You can also use these commands directly</i>:
1. Tap /join to add yourself to the queue.
2. Tap /leave if you no longer need your spot.
3. Tap /clear to declare new queue or refresh existing one.
4. Use /next to revoke current person in line.
"""


@default_router.message(CommandStart())
async def command_start(message: Message):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="Queue Status", callback_data=GetQueueCallback().pack())
    await message.reply(start_text, reply_markup=keyboard.as_markup())