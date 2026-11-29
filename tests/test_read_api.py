from datetime import UTC, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
    from retail_scraper_backend.database.connection import Base
    from retail_scraper_backend.database.session import get_db
    from retail_scraper_backend.main import app
    from retail_scraper_backend.models import Product, Retailer, RetailerProduct

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        console = Product(name="Console", ean="0012345678905")
        accessory = Product(name="100% Genuine Controller")
        first = Retailer(name="First retailer", website="https://first.example")
        second = Retailer(name="Second retailer", website="https://second.example")
        session.add_all(
            [
                RetailerProduct(
                    product=console,
                    retailer=first,
                    retailer_sku="a",
                    product_url="https://first.example/console",
                    current_price=Decimal("499.99"),
                    currency="EUR",
                    availability_status="in_stock",
                    last_checked_at=datetime.now(UTC),
                ),
                RetailerProduct(
                    product=console,
                    retailer=second,
                    retailer_sku="b",
                    product_url="https://second.example/console",
                    current_price=Decimal("489.50"),
                    currency="EUR",
                    availability_status="out_of_stock",
                    last_checked_at=datetime.now(UTC),
                ),
                accessory,
            ]
        )
        session.commit()

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        del app.dependency_overrides[get_db]
        engine.dispose()


def test_product_search_detail_and_pagination(client):
    response = client.get("/products", params={"q": "CONSOLE"})
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 1
    assert products[0]["ean"] == "0012345678905"
    assert client.get(f"/products/{products[0]['id']}").json() == products[0]

    wildcard = client.get("/products", params={"q": "%"})
    assert [product["name"] for product in wildcard.json()] == [
        "100% Genuine Controller"
    ]

    all_products = client.get("/products").json()
    first_page = client.get("/products", params={"limit": 1, "offset": 0}).json()
    second_page = client.get("/products", params={"limit": 1, "offset": 1}).json()
    assert first_page + second_page == all_products
    assert client.get("/products/999999").status_code == 404


def test_retailer_product_comparison_and_detail(client):
    product = client.get("/products", params={"q": "console"}).json()[0]
    listings = client.get(
        "/retailer-products", params={"product_id": product["id"]}
    ).json()
    assert len(listings) == 2
    assert {item["retailer"]["name"] for item in listings} == {
        "First retailer",
        "Second retailer",
    }
    assert {item["current_price"] for item in listings} == {"499.99", "489.50"}
    assert client.get(f"/retailer-products/{listings[0]['id']}").json() == listings[0]
    pages = [
        client.get(
            "/retailer-products",
            params={"product_id": product["id"], "limit": 1, "offset": offset},
        ).json()[0]
        for offset in range(2)
    ]
    assert pages == listings
    filtered = client.get(
        "/retailer-products",
        params={"product_id": product["id"], "retailer_id": listings[0]["retailer_id"]},
    ).json()
    assert filtered == [listings[0]]
    assert client.get("/retailer-products", params={"product_id": 999999}).json() == []
    assert client.get("/retailer-products/999999").status_code == 404


def test_pagination_validation_and_no_write_endpoints(client):
    for path in ("/products", "/retailer-products"):
        assert client.get(path, params={"limit": 101}).status_code == 422
        assert client.get(path, params={"limit": 100}).status_code == 200
        assert client.get(path, params={"limit": 0}).status_code == 422
        assert client.get(path, params={"offset": -1}).status_code == 422
        assert client.post(path, json={}).status_code == 405
        assert client.delete(f"{path}/1").status_code == 405
    assert client.get("/products", params={"q": ""}).status_code == 422
    assert client.get("/retailer-products", params={"product_id": 0}).status_code == 422
