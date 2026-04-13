from __future__ import annotations

import logging

from telegram import BotCommand
from telegram.ext import Application, CommandHandler

from bot.handlers import error_handler, grafik, hatirlat, start, suladim, yardim
from bot.scheduler import ReminderScheduler
from bot.storage import JsonStorage
from config import settings


logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
LOGGER = logging.getLogger(__name__)


def build_application() -> Application:
    storage = JsonStorage(settings.data_file)
    scheduler = ReminderScheduler(
        storage=storage,
        timezone=settings.timezone,
        check_interval_seconds=settings.reminder_check_interval_seconds,
    )

    async def on_startup(application: Application) -> None:
        application.bot_data["storage"] = storage
        application.bot_data["scheduler"] = scheduler
        await application.bot.set_my_commands(
            commands=[
                BotCommand("start", "Botu baslat ve tanitim mesaji goster"),
                BotCommand("yardim", "Komut listesini goster"),
                BotCommand("suladim", "Su anki sulamayi kaydet"),
                BotCommand("hatirlat", "X gun sonraya hatirlatma kur"),
                BotCommand("grafik", "Sulama gecmisi grafigi gonder"),
            ]
        )
        scheduler.start(application)
        LOGGER.info("Bot baslatildi.")

    async def on_shutdown(application: Application) -> None:
        scheduler.stop()
        LOGGER.info("Bot kapatildi.")

    application = (
        Application.builder()
        .token(settings.bot_token)
        .post_init(on_startup)
        .post_shutdown(on_shutdown)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("yardim", yardim))
    application.add_handler(CommandHandler("suladim", suladim))
    application.add_handler(CommandHandler("hatirlat", hatirlat))
    application.add_handler(CommandHandler("grafik", grafik))

    application.add_error_handler(error_handler)

    return application


def main() -> None:
    application = build_application()
    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
