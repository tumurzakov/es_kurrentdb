from decimal import Decimal
from typing import Union
from uuid import UUID

from eventsourcing.application import Application

from .domain import Order


class OrdersApplication(Application):
    """Application layer using configured persistence."""

    def __init__(
        self,
        persistence_module: str,
        kurrentdb_uri: str,
        **kwargs: object,
    ) -> None:
        merged_env = {
            "PERSISTENCE_MODULE": persistence_module,
            "KURRENTDB_URI": kurrentdb_uri,
        }
        incoming_env = kwargs.pop("env", None) or {}
        merged_env.update(incoming_env)
        super().__init__(env=merged_env)

    def create_order(
        self, customer: str, total_amount: Union[Decimal, float, str]
    ) -> UUID:
        order = Order(customer=customer, total_amount=total_amount)
        self.save(order)
        return order.id

    def add_payment(
        self, order_id: UUID, amount: Union[Decimal, float, str]
    ) -> None:
        order = self.repository.get(order_id)
        order.add_payment(amount)
        self.save(order)

    def get_order(self, order_id: UUID) -> Order:
        return self.repository.get(order_id)

