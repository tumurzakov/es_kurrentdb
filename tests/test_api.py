import os
from uuid import UUID

import pytest
from httpx import ASGITransport, AsyncClient

from app.api import create_app
from app.config import AppConfig


def _config_from_env() -> AppConfig:
    dsn = os.getenv("TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("TEST_POSTGRES_DSN not set; skipping integration test.")
    kdb_uri = os.getenv("TEST_KURRENTDB_URI", "esdb://localhost:2113?tls=false")
    return AppConfig(
        kurrentdb_uri=kdb_uri,
        postgres_dsn=dsn,
        persistence_module=os.getenv(
            "TEST_PERSISTENCE_MODULE", "eventsourcing.popo"
        ),
        projection_batch_size=5,
    )


@pytest.mark.asyncio
async def test_order_happy_path():
    config = _config_from_env()
    app = create_app(config)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        create_resp = await client.post(
            "/orders",
            json={"customer": "Acme", "total_amount": 50.0},
        )
        assert create_resp.status_code == 200
        created = create_resp.json()
        order_id = UUID(created["order_id"])

        pay_resp = await client.post(
            f"/orders/{order_id}/payments",
            json={"amount": 50.0},
        )
        assert pay_resp.status_code == 200
        paid = pay_resp.json()
        assert paid["status"] == "paid"
        assert paid["paid_amount"] == pytest.approx(50.0)

        get_resp = await client.get(f"/orders/{order_id}")
        assert get_resp.status_code == 200
        fetched = get_resp.json()
        assert fetched["order_id"] == str(order_id)
        assert fetched["status"] == "paid"

