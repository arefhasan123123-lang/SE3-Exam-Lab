"""Session 08 — Singleton: one application configuration for the whole process."""

from __future__ import annotations

import threading


class AppConfig:
    _instance: "AppConfig | None" = None
    _lock = threading.Lock()

    def __new__(cls) -> "AppConfig":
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
        self.currency = "USD"
        self.tax_rate = 0.05
        self.delivery_fee = 2.5
        self.payment_limit = 1000.0
        self.channels = ("email", "sms")
        self._initialized = True

    @classmethod
    def reset(cls) -> None:
        """Only for tests: removes the global instance."""
        with cls._lock:
            cls._instance = None
