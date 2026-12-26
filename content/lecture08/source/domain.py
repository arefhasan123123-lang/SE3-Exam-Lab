"""Session 08 — Capstone domain model: line items, combos, and order lifecycle."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol


class LineItem(Protocol):
    def subtotal(self) -> float: ...
    def describe(self) -> str: ...


@dataclass(frozen=True)
class OrderItem:
    name: str
    unit_price: float
    quantity: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("item name is required")
        if self.unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")

    def subtotal(self) -> float:
        return round(self.unit_price * self.quantity, 2)

    def describe(self) -> str:
        return f"{self.name} x{self.quantity}"


@dataclass(frozen=True)
class Combo:
    """Composite: a combo and a single item share the same LineItem contract."""

    name: str
    items: tuple[LineItem, ...]
    discount_rate: float = 0.0

    def __post_init__(self) -> None:
        if not self.items:
            raise ValueError("a combo needs at least one item")
        if not 0.0 <= self.discount_rate < 1.0:
            raise ValueError("discount_rate must be in [0, 1)")

    def subtotal(self) -> float:
        base = sum(item.subtotal() for item in self.items)
        return round(base * (1.0 - self.discount_rate), 2)

    def describe(self) -> str:
        return f"{self.name} ({len(self.items)} items, -{self.discount_rate:.0%})"


class OrderStatus(Enum):
    CREATED = "created"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class Order:
    order_id: str
    customer_id: str
    restaurant_id: str
    items: tuple[LineItem, ...]
    total: float = 0.0
    paid: bool = False
    status: OrderStatus = field(init=False, default=OrderStatus.CREATED)
    _state: Any = field(init=False, repr=False, default=None)

    def __post_init__(self) -> None:
        if not self.order_id.strip() or not self.customer_id.strip():
            raise ValueError("order_id and customer_id are required")
        if not self.items:
            raise ValueError("an order needs at least one item")
        # Local import avoids a module-level cycle: states.py imports domain.
        from states import CreatedState

        self._state = CreatedState(self)

    @property
    def subtotal(self) -> float:
        return round(sum(item.subtotal() for item in self.items), 2)

    def change_state(self, state: Any) -> None:
        self._state = state
        self.status = state.status

    # The context delegates every action to the current state object.
    def confirm(self) -> None:
        self._state.confirm()

    def start_preparing(self) -> None:
        self._state.start_preparing()

    def mark_ready(self) -> None:
        self._state.mark_ready()

    def pick_up(self) -> None:
        self._state.pick_up()

    def deliver(self) -> None:
        self._state.deliver()

    def cancel(self) -> None:
        self._state.cancel()
