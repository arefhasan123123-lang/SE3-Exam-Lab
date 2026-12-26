"""Session 08 — Decorator: compose pricing rules around a base total."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol


def money(value: float) -> float:
    """Financial rounding: half-up, not Python's binary banker's rounding."""
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class Pricing(Protocol):
    def total(self, subtotal: float) -> float: ...


class BasePrice:
    def total(self, subtotal: float) -> float:
        if subtotal < 0:
            raise ValueError("subtotal cannot be negative")
        return money(subtotal)


class PricingDecorator:
    def __init__(self, wrapped: Pricing) -> None:
        self.wrapped = wrapped

    def total(self, subtotal: float) -> float:
        return self.wrapped.total(subtotal)


class DeliveryFee(PricingDecorator):
    def __init__(self, wrapped: Pricing, fee: float = 2.5, free_over: float | None = None) -> None:
        super().__init__(wrapped)
        if fee < 0:
            raise ValueError("fee cannot be negative")
        self.fee = fee
        self.free_over = free_over

    def total(self, subtotal: float) -> float:
        value = super().total(subtotal)
        if self.free_over is not None and subtotal >= self.free_over:
            return money(value)
        return money(value + self.fee)


class Tax(PricingDecorator):
    def __init__(self, wrapped: Pricing, rate: float = 0.05) -> None:
        super().__init__(wrapped)
        if not 0.0 <= rate < 1.0:
            raise ValueError("tax rate must be in [0, 1)")
        self.rate = rate

    def total(self, subtotal: float) -> float:
        return money(super().total(subtotal) * (1.0 + self.rate))


class Discount(PricingDecorator):
    def __init__(self, wrapped: Pricing, rate: float = 0.1) -> None:
        super().__init__(wrapped)
        if not 0.0 <= rate < 1.0:
            raise ValueError("discount rate must be in [0, 1)")
        self.rate = rate

    def total(self, subtotal: float) -> float:
        return money(super().total(subtotal) * (1.0 - self.rate))


def standard_pricing(fee: float = 2.5, tax_rate: float = 0.05) -> Pricing:
    """Base -> delivery fee -> tax (the PDF's decorator stacking idea)."""
    return Tax(DeliveryFee(BasePrice(), fee), tax_rate)


def free_delivery_pricing(
    threshold: float = 30.0, fee: float = 2.5, tax_rate: float = 0.05
) -> Pricing:
    return Tax(DeliveryFee(BasePrice(), fee, free_over=threshold), tax_rate)


def discounted_pricing(
    rate: float, fee: float = 2.5, tax_rate: float = 0.05
) -> Pricing:
    """Discount the subtotal first, then add delivery and tax."""
    return Tax(DeliveryFee(Discount(BasePrice(), rate), fee), tax_rate)
