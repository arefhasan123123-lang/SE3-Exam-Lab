"""Session 03 — Factory Method: subclasses decide which object to create."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Notification(ABC):
    def __init__(self, recipient: str) -> None:
        self.recipient = recipient

    @abstractmethod
    def send(self, message: str) -> str:
        """Send the message and return a transport receipt."""


class EmailNotification(Notification):
    def send(self, message: str) -> str:
        return f"EMAIL to {self.recipient}: {message}"


class SMSNotification(Notification):
    def send(self, message: str) -> str:
        return f"SMS to {self.recipient}: {message}"


class PushNotification(Notification):
    def send(self, message: str) -> str:
        return f"PUSH to {self.recipient}: {message}"


class NotificationCreator(ABC):
    @abstractmethod
    def create(self, recipient: str) -> Notification:
        """Factory Method."""

    def notify(self, recipient: str, message: str) -> str:
        notification = self.create(recipient)
        return notification.send(message)


class EmailCreator(NotificationCreator):
    def create(self, recipient: str) -> Notification:
        return EmailNotification(recipient)


class SMSCreator(NotificationCreator):
    def create(self, recipient: str) -> Notification:
        return SMSNotification(recipient)


class PushCreator(NotificationCreator):
    def create(self, recipient: str) -> Notification:
        return PushNotification(recipient)


def send_notification(channel: str, recipient: str, message: str) -> str:
    """A tiny registry-based simple factory for the CLI/API boundary."""
    creators: dict[str, NotificationCreator] = {
        "email": EmailCreator(),
        "sms": SMSCreator(),
        "push": PushCreator(),
    }
    try:
        creator = creators[channel]
    except KeyError as exc:
        raise ValueError(f"unsupported channel: {channel}") from exc
    return creator.notify(recipient, message)


if __name__ == "__main__":
    for channel in ("email", "sms", "push"):
        print(send_notification(channel, "lina@example.com", "Lab starts at 10:00"))
