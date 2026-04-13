from __future__ import annotations

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram.ext import Application

from bot.storage import JsonStorage

LOGGER = logging.getLogger(__name__)


class ReminderScheduler:
    def __init__(self, storage: JsonStorage, timezone: ZoneInfo, check_interval_seconds: int = 30) -> None:
        self.storage = storage
        self.timezone = timezone
        self.check_interval_seconds = check_interval_seconds
        self.application: Application | None = None
        self.scheduler = AsyncIOScheduler(timezone=self.timezone)

    def start(self, application: Application) -> None:
        if self.scheduler.running:
            return

        self.application = application
        self.scheduler.add_job(
            self._check_reminders,
            trigger="interval",
            seconds=self.check_interval_seconds,
            id="reminder_check",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )
        self.scheduler.start()
        LOGGER.info("Hatirlatma scheduler baslatildi.")

    def stop(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            LOGGER.info("Hatirlatma scheduler durduruldu.")

    async def _check_reminders(self) -> None:
        if self.application is None:
            return

        now = datetime.now(self.timezone)
        due_items = self.storage.get_due_reminders(now)

        for reminder in due_items:
            chat_id = reminder["chat_id"]
            due_iso = reminder["sonraki_hatirlatma_zamani"]
            days = reminder.get("aktif_hatirlatma_gun")

            try:
                await self.application.bot.send_message(
                    chat_id=chat_id,
                    text=(
                        "Cilegini sulama zamani geldi.\n"
                        f"Planlanan periyot: {days} gun"
                    ),
                )
                # Ayni hatirlatmanin tekrar gonderilmesini engelle.
                self.storage.clear_reminder_if_due(chat_id=chat_id, due_time_iso=due_iso)
            except Exception:
                LOGGER.exception("Hatirlatma gonderilemedi. chat_id=%s", chat_id)
