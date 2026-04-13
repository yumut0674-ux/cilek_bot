from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from threading import RLock
from typing import Any

LOGGER = logging.getLogger(__name__)


class JsonStorage:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path
        self._lock = RLock()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        if not self.file_path.exists():
            self._write_data({"users": {}})

    def _read_data(self) -> dict[str, Any]:
        with self._lock:
            try:
                with self.file_path.open("r", encoding="utf-8") as file:
                    data = json.load(file)
                if not isinstance(data, dict):
                    raise ValueError("JSON kok nesnesi dict olmali.")
                if "users" not in data or not isinstance(data["users"], dict):
                    data["users"] = {}
                return data
            except json.JSONDecodeError:
                backup_name = (
                    self.file_path.parent
                    / f"{self.file_path.stem}.corrupt.{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.json"
                )
                shutil.copy2(self.file_path, backup_name)
                LOGGER.exception("JSON bozuk. Yedek alindi: %s", backup_name)
                clean_data = {"users": {}}
                self._write_data(clean_data)
                return clean_data

    def _write_data(self, data: dict[str, Any]) -> None:
        with self._lock:
            temp_path = self.file_path.with_suffix(".tmp")
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            temp_path.replace(self.file_path)

    def _get_or_create_user(self, users: dict[str, Any], chat_id: int) -> dict[str, Any]:
        user_key = str(chat_id)
        if user_key not in users:
            users[user_key] = {
                "chat_id": chat_id,
                "sulama_gecmisi": [],
                "aktif_hatirlatma_gun": None,
                "sonraki_hatirlatma_zamani": None,
            }

        user = users[user_key]
        user.setdefault("chat_id", chat_id)
        user.setdefault("sulama_gecmisi", [])
        user.setdefault("aktif_hatirlatma_gun", None)
        user.setdefault("sonraki_hatirlatma_zamani", None)
        return user

    def add_watering_event(self, chat_id: int, when: datetime) -> dict[str, Any]:
        data = self._read_data()
        user = self._get_or_create_user(data["users"], chat_id)
        user["sulama_gecmisi"].append(when.isoformat())
        self._write_data(data)
        return user

    def set_reminder(self, chat_id: int, days: int, remind_at: datetime) -> dict[str, Any]:
        data = self._read_data()
        user = self._get_or_create_user(data["users"], chat_id)
        user["aktif_hatirlatma_gun"] = days
        user["sonraki_hatirlatma_zamani"] = remind_at.isoformat()
        self._write_data(data)
        return user

    def clear_reminder_if_due(self, chat_id: int, due_time_iso: str) -> bool:
        data = self._read_data()
        user = self._get_or_create_user(data["users"], chat_id)
        if user.get("sonraki_hatirlatma_zamani") != due_time_iso:
            return False

        user["sonraki_hatirlatma_zamani"] = None
        self._write_data(data)
        return True

    def get_watering_history(self, chat_id: int) -> list[datetime]:
        data = self._read_data()
        user = self._get_or_create_user(data["users"], chat_id)

        parsed: list[datetime] = []
        for item in user.get("sulama_gecmisi", []):
            try:
                parsed.append(datetime.fromisoformat(item))
            except (TypeError, ValueError):
                LOGGER.warning("Gecersiz sulama kaydi atlandi: %s", item)
        return parsed

    def get_due_reminders(self, now: datetime) -> list[dict[str, Any]]:
        data = self._read_data()
        due_items: list[dict[str, Any]] = []

        for raw_user in data.get("users", {}).values():
            remind_at_iso = raw_user.get("sonraki_hatirlatma_zamani")
            if not remind_at_iso:
                continue

            try:
                remind_at = datetime.fromisoformat(remind_at_iso)
            except (TypeError, ValueError):
                LOGGER.warning("Gecersiz hatirlatma zamani atlandi: %s", remind_at_iso)
                continue

            if remind_at <= now:
                due_items.append(
                    {
                        "chat_id": int(raw_user["chat_id"]),
                        "aktif_hatirlatma_gun": raw_user.get("aktif_hatirlatma_gun"),
                        "sonraki_hatirlatma_zamani": remind_at_iso,
                    }
                )

        return due_items
