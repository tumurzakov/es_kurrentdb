from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional, Union
from uuid import UUID

from eventsourcing.domain import Aggregate


class Order(Aggregate):
    """Order aggregate with simple payment tracking."""

    def __init__(
        self,
        customer: str,
        total_amount: Union[Decimal, float, str],
        id: Optional[UUID] = None,
    ) -> None:
        self.customer = customer
        self.total_amount = Decimal(str(total_amount))
        self.paid_amount = Decimal("0")
        self.status = "pending"
        if id is not None:
            self._id = id  # pragma: no cover - used when upcasting with explicit id

    @property
    def outstanding_amount(self) -> Decimal:
        return max(self.total_amount - self.paid_amount, Decimal("0"))

    def add_payment(self, amount: Union[Decimal, float, str]) -> None:
        amount_decimal = Decimal(str(amount))
        if amount_decimal <= 0:
            raise ValueError("Payment amount must be positive")
        self.trigger_event(self.PaymentAdded, amount=amount_decimal)

    class PaymentAdded(Aggregate.Event):
        amount: Decimal

        def mutate(self, aggregate: "Order") -> "Order":
            aggregate.paid_amount += self.amount
            aggregate.status = (
                "paid" if aggregate.paid_amount >= aggregate.total_amount else "open"
            )
            aggregate.modified_on = self.timestamp
            return aggregate

    @property
    def is_paid(self) -> bool:
        return self.paid_amount >= self.total_amount


__all__ = ["Order"]

