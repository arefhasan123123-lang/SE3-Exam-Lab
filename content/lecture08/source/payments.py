"""Session 08 — Factory + Proxy for payment methods."""

from __future__ import annotations

from typing import Protocol


class PaymentMethod(Protocol):
    def pay(self, amount: float) -> str: ...


class CardPayment:
    def __init__(self, card_last4: str = "4242") -> None:
        self.card_last4 = card_last4

    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")
        return f"card ****{self.card_last4}: charged ${amount:.2f}"


class CashPayment:
    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")
        return f"cash on delivery: ${amount:.2f}"


class PaymentFactory:
    def __init__(self) -> None:
        self._builders: dict[str, callable] = {
            "card": lambda: CardPayment("4242"),
            "cash": lambda: CashPayment(),
        }

    def register(self, name: str, builder: callable) -> None:
        self._builders[name] = builder

    def create(self, name: str) -> PaymentMethod:
        try:
            return self._builders[name]()
        except KeyError as exc:
            raise ValueError(f"unknown payment method: {name}") from exc


class PaymentProxy:
    """Protection proxy: enforce a limit and log every attempt."""

    def __init__(self, method: PaymentMethod, limit: float, log: list[str] | None = None) -> None:
        self._method = method
        self._limit = limit
        self.log = log if log is not None else []

    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self._limit:
            self.log.append(f"blocked {amount:.2f} above limit {self._limit:.2f}")
            raise PermissionError(
                f"amount {amount:.2f} exceeds the payment limit {self._limit:.2f}"
            )
        self.log.append(f"authorized {amount:.2f}")
        return self._method.pay(amount)


def default_payment_factory() -> PaymentFactory:
    return PaymentFactory()
