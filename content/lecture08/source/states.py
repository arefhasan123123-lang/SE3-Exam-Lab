"""Session 08 — State pattern for the order lifecycle."""

from __future__ import annotations

from abc import ABC, abstractmethod

from domain import Order, OrderStatus


class InvalidTransition(Exception):
    pass


class OrderState(ABC):
    status: OrderStatus

    def __init__(self, order: Order) -> None:
        self.order = order

    def _invalid(self, action: str) -> None:
        raise InvalidTransition(
            f"cannot {action} an order in state '{self.order.status.value}'"
        )

    def confirm(self) -> None:
        self._invalid("confirm")

    def start_preparing(self) -> None:
        self._invalid("start preparing")

    def mark_ready(self) -> None:
        self._invalid("mark ready")

    def pick_up(self) -> None:
        self._invalid("pick up")

    def deliver(self) -> None:
        self._invalid("deliver")

    def cancel(self) -> None:
        self._invalid("cancel")


class CreatedState(OrderState):
    status = OrderStatus.CREATED

    def confirm(self) -> None:
        self.order.change_state(ConfirmedState(self.order))

    def cancel(self) -> None:
        self.order.change_state(CancelledState(self.order))


class ConfirmedState(OrderState):
    status = OrderStatus.CONFIRMED

    def start_preparing(self) -> None:
        self.order.change_state(PreparingState(self.order))

    def cancel(self) -> None:
        self.order.change_state(CancelledState(self.order))


class PreparingState(OrderState):
    status = OrderStatus.PREPARING

    def mark_ready(self) -> None:
        self.order.change_state(ReadyState(self.order))


class ReadyState(OrderState):
    status = OrderStatus.READY

    def pick_up(self) -> None:
        self.order.change_state(PickedUpState(self.order))


class PickedUpState(OrderState):
    status = OrderStatus.PICKED_UP

    def deliver(self) -> None:
        self.order.change_state(DeliveredState(self.order))


class DeliveredState(OrderState):
    status = OrderStatus.DELIVERED


class CancelledState(OrderState):
    status = OrderStatus.CANCELLED
