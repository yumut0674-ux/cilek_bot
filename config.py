from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Settings:
    bot_token: str
    data_file: Path
    chart_dir: Path
    timezone: ZoneInfo
    reminder_check_interval_seconds: int

    @classmethod
    def load(cls) -> "Settings":
        load_dotenv()

        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise RuntimeError("BOT_TOKEN bulunamadi. Lutfen .env dosyasini kontrol edin.")

        reminder_interval = int(os.getenv("REMINDER_CHECK_INTERVAL_SECONDS", "30"))
        if reminder_interval < 10:
            reminder_interval = 10

        return cls(
            bot_token=token,
            data_file=BASE_DIR / "data" / "reminders.json",
            chart_dir=BASE_DIR / "data" / "charts",
            timezone=ZoneInfo("Europe/Istanbul"),
            reminder_check_interval_seconds=reminder_interval,
        )

    def now(self) -> datetime:
        return datetime.now(self.timezone)


def format_dt(dt: datetime) -> str:
    return dt.astimezone(ZoneInfo("Europe/Istanbul")).strftime("%d.%m.%Y %H:%M")


settings = Settings.load()
