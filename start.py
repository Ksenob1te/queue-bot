import asyncio
import logging
from src.telegram import bot, dp
from src.redis_pool import redis_manager
from src.logging_setup import setup_logging


async def main():
    await redis_manager.connect()
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot)


if __name__ == "__main__":
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting queue mephi bot.")

    try:
        logging.info("Starting bot")
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        asyncio.run(redis_manager.close())
        logging.info("Bot stopped")