"""Session 08 — Application service: orchestration, not business rules."""

from __future__ import annotations

from config import AppConfig
from domain import LineItem, Order
from notifications import AuditDecorator, Notifier
from payments import PaymentFactory, PaymentProxy
from pricing import Pricing
from repository import OrderRepository
from templates import TemplateRegistry


class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        pricing: Pricing,
        payments: PaymentFactory,
        notifier: Notifier,
        templates: TemplateRegistry,
        config: AppConfig,
    ) -> None:
        self.repository = repository
        self.pricing = pricing
        self.payments = payments
        self.notifier = notifier
        self.templates = templates
        self.config = config

    def place_order(
        self,
        order_id: str,
        customer_id: str,
        restaurant_id: str,
        items: list[LineItem],
        pricing: Pricing | None = None,
    ) -> Order:
        if not items:
            raise ValueError("an order needs at least one item")
        subtotal = round(sum(item.subtotal() for item in items), 2)
        total = (pricing or self.pricing).total(subtotal)
        order = Order(
            order_id=order_id,
            customer_id=customer_id,
            restaurant_id=restaurant_id,
            items=tuple(items),
            total=round(total, 2),
        )
        self.repository.save(order)
        self.notifier.send(f"order {order_id}", f"created total={order.total:.2f}")
        return order

    def place_from_template(
        self,
        template_name: str,
        order_id: str,
        customer_id: str,
        restaurant_id: str,
        pricing: Pricing | None = None,
    ) -> Order:
        template = self.templates.get(template_name)
        return self.place_order(
            order_id, customer_id, restaurant_id, list(template.items), pricing
        )

    def pay(self, order_id: str, method: str) -> str:
        order = self.repository.get(order_id)
        if order.paid:
            raise ValueError("order is already paid")
        if order.status.value == "cancelled":
            raise ValueError("cannot pay a cancelled order")
        proxy = PaymentProxy(
            self.payments.create(method), self.config.payment_limit
        )
        receipt = proxy.pay(order.total)
        order.paid = True
        self.repository.save(order)
        self.notifier.send(f"order {order_id}", f"paid {order.total:.2f}")
        return receipt

    def transition(self, order_id: str, action: str) -> Order:
        order = self.repository.get(order_id)
        old = order.status.value
        try:
            method = getattr(order, action)
        except AttributeError as exc:
            raise ValueError(f"unknown action: {action}") from exc
        method()
        self.repository.save(order)
        self.notifier.send(f"order {order_id}", f"{old} -> {order.status.value}")
        return order


def build_service() -> tuple[OrderService, AuditDecorator]:
    from notifications import build_notifier
    from payments import default_payment_factory
    from pricing import standard_pricing
    from repository import InMemoryOrderRepository
    from templates import default_templates

    config = AppConfig()
    audit = build_notifier(config.channels)
    service = OrderService(
        repository=InMemoryOrderRepository(),
        pricing=standard_pricing(config.delivery_fee, config.tax_rate),
        payments=default_payment_factory(),
        notifier=audit,
        templates=default_templates(),
        config=config,
    )
    return service, audit
