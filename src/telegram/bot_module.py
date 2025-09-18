from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from ..env_config import env
from .handlers import *

bot: Bot = Bot(token=env.telegram.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp: Dispatcher = Dispatcher()

dp.include_router(default_router)
dp.include_router(queue_router)
dp.include_router(join_router)
dp.include_router(leave_router)
dp.include_router(next_router)
dp.include_router(clear_router)
