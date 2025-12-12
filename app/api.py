from __future__ import annotations

from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException

from .application import OrdersApplication
from .config import AppConfig
from .database import Database
from .domain import Order
from .projection import OrderProjector
from .read_model import OrderReadModel
from .schemas import AddPaymentRequest, CreateOrderRequest, OrderResponse


def create_app(config: AppConfig) -> FastAPI:
    """Builds FastAPI app with dependencies wired."""
    orders_app = OrdersApplication(
        persistence_module=config.persistence_module,
        kurrentdb_uri=config.kurrentdb_uri,
    )
    database = Database(config.postgres_dsn)
    read_model = OrderReadModel(database)
    projector = OrderProjector(
        app=orders_app,
        view=read_model,
        batch_size=config.projection_batch_size,
        reset_on_start=config.persistence_module == "eventsourcing.popo",
    )

    async def lifespan(_: FastAPI):
        yield
        database.close()

    app = FastAPI(
        title="CQRS/ES Orders Demo",
        version="0.1.0",
        lifespan=lifespan,
    )

    def get_app() -> OrdersApplication:
        return orders_app

    def get_projector() -> OrderProjector:
        return projector

    def get_view() -> OrderReadModel:
        return read_model

    @app.post("/orders", response_model=OrderResponse)
    async def create_order(
        payload: CreateOrderRequest,
        app_service: OrdersApplication = Depends(get_app),
        projector: OrderProjector = Depends(get_projector),
        view: OrderReadModel = Depends(get_view),
    ):
        order_id = app_service.create_order(
            customer=payload.customer,
            total_amount=payload.total_amount,
        )
        projector.catch_up()
        order = view.get_order(order_id)
        if not order:
            raise HTTPException(status_code=500, detail="Order projection missing")
        return OrderResponse(**order)

    @app.post("/orders/{order_id}/payments", response_model=OrderResponse)
    async def add_payment(
        order_id: UUID,
        payload: AddPaymentRequest,
        app_service: OrdersApplication = Depends(get_app),
        projector: OrderProjector = Depends(get_projector),
        view: OrderReadModel = Depends(get_view),
    ):
        app_service.add_payment(order_id=order_id, amount=payload.amount)
        projector.catch_up()
        order = view.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return OrderResponse(**order)

    @app.get("/orders/{order_id}", response_model=OrderResponse)
    async def get_order(
        order_id: UUID,
        projector: OrderProjector = Depends(get_projector),
        view: OrderReadModel = Depends(get_view),
    ):
        projector.catch_up()
        order = view.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return OrderResponse(**order)

    @app.get("/orders", response_model=list[OrderResponse])
    async def list_orders(
        projector: OrderProjector = Depends(get_projector),
        view: OrderReadModel = Depends(get_view),
    ):
        projector.catch_up()
        orders = view.list_orders()
        return [OrderResponse(**o) for o in orders]

    @app.get("/healthz")
    async def health():
        return {"status": "ok", "kurrentdb": config.kurrentdb_uri}

    return app

