import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from bot.config import Config
from bot.database import Database
from bot.handlers import admin, chat, payments, start
from bot.services.ai import AIService


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    config = Config.from_env()

    db = Database(config.db_path, config.free_requests)
    await db.connect()

    bot = Bot(config.bot_token)
    dp = Dispatcher()
    dp["db"] = db
    dp["ai"] = AIService(config)
    dp["config"] = config

    dp.include_routers(admin.router, payments.router, start.router, chat.router)

    await bot.set_my_commands(
        [
            BotCommand(command="menu", description="Меню"),
            BotCommand(command="paysupport", description="Поддержка по оплате"),
        ]
    )

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
