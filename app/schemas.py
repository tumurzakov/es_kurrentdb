from uuid import UUID

from pydantic import BaseModel, Field


class CreateOrderRequest(BaseModel):
    customer: str = Field(..., examples=["Acme Corp"])
    total_amount: float = Field(..., gt=0, description="Total order amount")


class AddPaymentRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Payment amount")


class OrderResponse(BaseModel):
    order_id: UUID
    customer: str
    total_amount: float
    paid_amount: float
    status: str
    updated_at: str

