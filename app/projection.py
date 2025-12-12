from __future__ import annotations

from typing import Iterable

from eventsourcing.utils import get_topic

from .application import OrdersApplication
from .domain import Order
from .read_model import OrderReadModel


class OrderProjector:
    """Pull-based projector that keeps Postgres read model in sync."""

    def __init__(
        self,
        app: OrdersApplication,
        view: OrderReadModel,
        batch_size: int = 50,
        reset_on_start: bool = False,
    ) -> None:
        self.app = app
        self.view = view
        self.batch_size = batch_size
        self.reset_on_start = reset_on_start
        self.topics = (
            get_topic(Order.Created),
            get_topic(Order.PaymentAdded),
        )

    def catch_up(self) -> None:
        last_seen = None if self.reset_on_start else self.view.get_offset()
        start = 1 if last_seen is None else last_seen + 1

        while True:
            notifications = self._select(start)
            if not notifications:
                break

            for notification in notifications:
                event = self.app.mapper.to_domain_event(notification)
                self.view.project(event)
                last_seen = notification.id

            if last_seen is not None:
                self.view.set_offset(last_seen)
                start = last_seen + 1

            if len(notifications) < self.batch_size:
                break

    def _select(self, start: int) -> Iterable:
        return self.app.notification_log.select(
            start=start,
            limit=self.batch_size,
            stop=None,
            topics=self.topics,
            inclusive_of_start=True,
        )

