from __future__ import annotations

import logging
from datetime import datetime
from datetime import timedelta
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from bot.chart import create_watering_chart
from bot.storage import JsonStorage
from config import format_dt, settings

LOGGER = logging.getLogger(__name__)

HELP_TEXT = (
    "Kullanilabilir komutlar:\n"
    "/suladim - Su an suladigini kaydeder\n"
    "/hatirlat X - X gun sonra hatirlatma kurar\n"
    "/grafik - Sulama gecmisinin grafigini gonderir\n"
    "/yardim - Bu yardim mesajini gosterir"
)


def _storage(context: ContextTypes.DEFAULT_TYPE) -> JsonStorage:
    return context.application.bot_data["storage"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return

    message = (
        "Merhaba. Ben cilek sulama takip botuyum.\n"
        "Sulama kaydi tutabilir, hatirlatma kurabilir ve grafik olusturabilirim.\n\n"
        f"{HELP_TEXT}"
    )
    await update.effective_message.reply_text(message)


async def yardim(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text(HELP_TEXT)


async def suladim(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat or not update.effective_message:
        return

    chat_id = update.effective_chat.id
    now = settings.now()

    user = _storage(context).add_watering_event(chat_id=chat_id, when=now)
    last_iso = user["sulama_gecmisi"][-1]

    await update.effective_message.reply_text(
        "Sulama kaydi alindi.\n"
        f"Son sulama: {format_dt(datetime.fromisoformat(last_iso))}"
    )


async def hatirlat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat or not update.effective_message:
        return

    chat_id = update.effective_chat.id

    if len(context.args) != 1:
        await update.effective_message.reply_text(
            "Kullanim: /hatirlat X\nOrnek: /hatirlat 3"
        )
        return

    try:
        days = int(context.args[0])
        if days <= 0:
            raise ValueError
    except ValueError:
        await update.effective_message.reply_text(
            "X pozitif bir tam sayi olmali.\nKullanim: /hatirlat 3"
        )
        return

    now = settings.now()
    remind_at = now + timedelta(days=days)
    _storage(context).set_reminder(chat_id=chat_id, days=days, remind_at=remind_at)

    await update.effective_message.reply_text(
        "Hatirlatma ayarlandi.\n"
        f"Bir sonraki hatirlatma: {format_dt(remind_at)}"
    )


async def grafik(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat or not update.effective_message:
        return

    chat_id = update.effective_chat.id
    history = _storage(context).get_watering_history(chat_id)

    if len(history) < 1:
        await update.effective_message.reply_text(
            "Grafik olusturmak icin once en az bir sulama kaydi gerekli."
        )
        return

    chart_path = create_watering_chart(history=history, output_dir=settings.chart_dir)
    if chart_path is None:
        await update.effective_message.reply_text("Grafik olusturulamadi.")
        return

    try:
        with chart_path.open("rb") as image_file:
            await update.effective_message.reply_photo(
                photo=image_file,
                caption="Sulama gecmisi grafigi",
            )
    finally:
        Path(chart_path).unlink(missing_ok=True)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    LOGGER.exception("Beklenmeyen hata", exc_info=context.error)

    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "Beklenmeyen bir hata olustu. Lutfen tekrar deneyin."
        )
