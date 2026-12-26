"""Session 08 — Decorator: build a notification pipeline by wrapping channels."""

from __future__ import annotations

from typing import Protocol


class Notifier(Protocol):
    def send(self, subject: str, message: str) -> list[str]: ...


class ConsoleNotifier:
    def send(self, subject: str, message: str) -> list[str]:
        return [f"[console] {subject}: {message}"]


class NotifierDecorator:
    def __init__(self, wrapped: Notifier) -> None:
        self._wrapped = wrapped

    def send(self, subject: str, message: str) -> list[str]:
        return self._wrapped.send(subject, message)


class EmailDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[email] {subject}: {message}"]


class SMSDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[sms] {subject}: {message}"]


class AuditDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.log: list[str] = []

    def send(self, subject: str, message: str) -> list[str]:
        self.log.append(f"{subject}: {message}")
        return super().send(subject, message)


def build_notifier(channels: tuple[str, ...] = ("email", "sms")) -> AuditDecorator:
    """Stack only the channels selected in configuration."""
    notifier: Notifier = ConsoleNotifier()
    if "email" in channels:
        notifier = EmailDecorator(notifier)
    if "sms" in channels:
        notifier = SMSDecorator(notifier)
    return AuditDecorator(notifier)
