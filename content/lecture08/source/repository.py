"""Session 08 — Repository boundary for order persistence."""

from __future__ import annotations

from typing import Protocol

from domain import Order


class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...
    def get(self, order_id: str) -> Order: ...
    def list(self) -> list[Order]: ...


class OrderNotFound(Exception):
    pass


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        try:
            return self._orders[order_id]
        except KeyError as exc:
            raise OrderNotFound(order_id) from exc

    def list(self) -> list[Order]:
        return list(self._orders.values())
