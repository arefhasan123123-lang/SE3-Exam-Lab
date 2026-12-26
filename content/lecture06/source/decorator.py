"""Session 06 — Decorator: wrap an object with the same interface."""

from __future__ import annotations

import base64
import zlib
from typing import Protocol


# ---------------------------------------------------------------------------
# Example 1: notification channels (the PDF's notification example)
# ---------------------------------------------------------------------------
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


class FacebookDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[facebook] {subject}: {message}"]


class SlackDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[slack] {subject}: {message}"]


class AuditDecorator(NotifierDecorator):
    """A behavior decorator: record every message without changing the channels."""

    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.log: list[str] = []

    def send(self, subject: str, message: str) -> list[str]:
        self.log.append(f"{subject}: {message}")
        return super().send(subject, message)


# ---------------------------------------------------------------------------
# Example 2: data source with compression and encryption (also in the PDF)
# ---------------------------------------------------------------------------
class DataSource(Protocol):
    def write(self, data: str) -> str: ...
    def read(self) -> str: ...


class FileDataSource:
    """In-memory stand-in for a file; the decorator interface is what matters."""

    def __init__(self) -> None:
        self._content = ""

    def write(self, data: str) -> str:
        self._content = data
        return self._content

    def read(self) -> str:
        return self._content


class DataSourceDecorator:
    def __init__(self, wrapped: DataSource) -> None:
        self._wrapped = wrapped

    def write(self, data: str) -> str:
        return self._wrapped.write(data)

    def read(self) -> str:
        return self._wrapped.read()


class CompressionDecorator(DataSourceDecorator):
    def write(self, data: str) -> str:
        payload = base64.b64encode(zlib.compress(data.encode("utf-8"))).decode("ascii")
        return super().write(payload)

    def read(self) -> str:
        payload = super().read()
        return zlib.decompress(base64.b64decode(payload)).decode("utf-8")


class EncryptionDecorator(DataSourceDecorator):
    """Reversible toy encryption; never use this in production."""

    def write(self, data: str) -> str:
        payload = base64.b64encode(data.encode("utf-8")[::-1]).decode("ascii")
        return super().write(payload)

    def read(self) -> str:
        payload = base64.b64decode(super().read()).decode("utf-8")
        return payload[::-1]


if __name__ == "__main__":
    notifier = AuditDecorator(SMSDecorator(EmailDecorator(ConsoleNotifier())))
    for line in notifier.send("Order O-1001", "your order is confirmed"):
        print(line)
    print("audit:", notifier.log)

    print("--- data source ---")
    source = EncryptionDecorator(CompressionDecorator(FileDataSource()))
    source.write("Name,Salary\nLina,100000\n")
    stored = source.read()
    print("round-trip ok:", "Lina,100000" in stored)
