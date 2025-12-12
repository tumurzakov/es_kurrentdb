from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, Iterable, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from .database import Database
from .domain import Order
from .models import OrderProjection, ProjectionOffset


class OrderReadModel:
    """Projects order events into a Postgres read model using SQLAlchemy."""

    def __init__(self, db: Database, projection_name: str = "orders") -> None:
        self.db = db
        self.projection_name = projection_name
        self.db.create_tables()

    def get_offset(self) -> Optional[int]:
        with self.db.session() as session:
            offset = session.get(ProjectionOffset, self.projection_name)
            return offset.last_notification if offset else None

    def set_offset(self, notification_id: int) -> None:
        with self.db.session() as session:
            offset = session.get(ProjectionOffset, self.projection_name)
            if offset:
                offset.last_notification = notification_id
            else:
                offset = ProjectionOffset(
                    projection_name=self.projection_name,
                    last_notification=notification_id,
                )
                session.add(offset)

    def project(self, event: Any) -> None:
        if isinstance(event, Order.Created):
            self._upsert_order(
                order_id=event.originator_id,
                customer=event.customer,
                total_amount=event.total_amount,
                paid_amount=Decimal("0"),
                status="pending",
            )
        elif isinstance(event, Order.PaymentAdded):
            self._apply_payment(event.originator_id, event.amount)

    def _upsert_order(
        self,
        order_id: UUID,
        customer: str,
        total_amount: Decimal,
        paid_amount: Decimal,
        status: str,
    ) -> None:
        with self.db.session() as session:
            projection = session.get(OrderProjection, order_id)
            if projection:
                projection.customer = customer
                projection.total_amount = total_amount
                projection.paid_amount = paid_amount
                projection.status = status
            else:
                projection = OrderProjection(
                    order_id=order_id,
                    customer=customer,
                    total_amount=total_amount,
                    paid_amount=paid_amount,
                    status=status,
                )
                session.add(projection)

    def _apply_payment(self, order_id: UUID, amount: Decimal) -> None:
        with self.db.session() as session:
            projection = session.get(OrderProjection, order_id)
            if projection:
                projection.paid_amount += amount
                projection.status = (
                    "paid" if projection.paid_amount >= projection.total_amount else "open"
                )

    def get_order(self, order_id: UUID) -> Optional[Dict[str, Any]]:
        with self.db.session() as session:
            projection = session.get(OrderProjection, order_id)
            if not projection:
                return None
            return self._projection_to_dict(projection)

    def list_orders(self) -> Iterable[Dict[str, Any]]:
        with self.db.session() as session:
            projections = session.query(OrderProjection).order_by(
                OrderProjection.updated_at.desc()
            ).all()
            return [self._projection_to_dict(p) for p in projections]

    def _projection_to_dict(self, projection: OrderProjection) -> Dict[str, Any]:
        """Convert OrderProjection model to dictionary for API response."""
        return {
            "order_id": str(projection.order_id),
            "customer": projection.customer,
            "total_amount": float(projection.total_amount),
            "paid_amount": float(projection.paid_amount),
            "status": projection.status,
            "updated_at": projection.updated_at.isoformat(),
        }

