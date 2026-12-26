"""Session 03 — Singleton: one shared instance, guarded for threads."""

from __future__ import annotations

import os
import threading


class ConfigManager:
    _instance: "ConfigManager | None" = None
    _lock = threading.Lock()

    def __new__(cls) -> "ConfigManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._data: dict[str, str] = {
            "app_name": "LabCourse",
            "environment": os.getenv("APP_ENV", "development"),
            "database_url": os.getenv("DATABASE_URL", "sqlite:///app.db"),
        }
        self._initialized = True

    def get(self, key: str, default: str | None = None) -> str | None:
        return self._data.get(key, default)

    def set(self, key: str, value: str) -> None:
        self._data[key] = value

    @classmethod
    def reset(cls) -> None:
        """Only for tests: removes the global instance."""
        with cls._lock:
            cls._instance = None


if __name__ == "__main__":
    a = ConfigManager()
    b = ConfigManager()
    a.set("app_name", "Software Engineering Lab")
    print("same instance:", a is b)
    print("shared value:", b.get("app_name"))
    print("database:", b.get("database_url"))
