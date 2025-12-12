from __future__ import annotations

from decimal import Decimal
from datetime import datetime
from uuid import UUID

from sqlalchemy import DECIMAL, BigInteger, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class OrderProjection(Base):
    """Read model projection for Order aggregates."""

    __tablename__ = "order_projections"

    order_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True
    )
    customer: Mapped[str] = mapped_column(Text, nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(
        DECIMAL(20, 2), nullable=False
    )
    paid_amount: Mapped[Decimal] = mapped_column(
        DECIMAL(20, 2), nullable=False
    )
    status: Mapped[str] = mapped_column(String, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class ProjectionOffset(Base):
    """Tracks last processed notification ID for each projection."""

    __tablename__ = "projection_offsets"

    projection_name: Mapped[str] = mapped_column(String, primary_key=True)
    last_notification: Mapped[int | None] = mapped_column(BigInteger, nullable=True)


