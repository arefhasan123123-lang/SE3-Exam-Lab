"""Session 08 — Prototype: reusable order templates that clone themselves."""

from __future__ import annotations

import copy
from dataclasses import dataclass

from domain import Combo, LineItem, OrderItem


@dataclass
class OrderTemplate:
    name: str
    items: tuple[LineItem, ...]
    note: str = ""

    def clone(self) -> "OrderTemplate":
        # Deep copy keeps the template and every clone independent.
        return copy.deepcopy(self)


class TemplateRegistry:
    def __init__(self) -> None:
        self._templates: dict[str, OrderTemplate] = {}

    def register(self, template: OrderTemplate) -> None:
        self._templates[template.name] = template

    def get(self, name: str) -> OrderTemplate:
        try:
            prototype = self._templates[name]
        except KeyError as exc:
            raise KeyError(f"unknown template: {name}") from exc
        return prototype.clone()

    @property
    def names(self) -> list[str]:
        return sorted(self._templates)


def default_templates() -> TemplateRegistry:
    registry = TemplateRegistry()
    registry.register(
        OrderTemplate(
            "family",
            (
                Combo(
                    "Family meal",
                    (OrderItem("Burger", 8.5, 2), OrderItem("Fries", 3.0, 2)),
                    discount_rate=0.10,
                ),
                OrderItem("Drink", 2.0, 2),
            ),
            note="feeds four",
        )
    )
    registry.register(
        OrderTemplate(
            "office",
            (OrderItem("Sandwich", 5.0, 10), OrderItem("Coffee", 2.5, 10)),
            note="meeting order",
        )
    )
    registry.register(
        OrderTemplate(
            "vegan",
            (
                Combo(
                    "Vegan bowl",
                    (OrderItem("Salad", 6.0, 1), OrderItem("Hummus", 4.0, 1)),
                    discount_rate=0.05,
                ),
            ),
            note="plant-based",
        )
    )
    return registry
