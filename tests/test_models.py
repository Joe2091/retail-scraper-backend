from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


@pytest.fixture
def session(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
    import retail_scraper_backend.models  # noqa: F401
    from retail_scraper_backend.database.connection import Base

    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def test_listing_history_and_store_relationships(session):
    from retail_scraper_backend.models import (
        PriceHistory,
        Product,
        Retailer,
        RetailerProduct,
        StockHistory,
        Store,
    )

    product = Product(name="Console")
    retailer = Retailer(name="Retailer", website="https://example.com")
    store = Store(
        retailer=retailer,
        name="Dublin",
        address="Main Street",
        city="Dublin",
        eircode="D01 ABC1",
        latitude=Decimal("53.349800"),
        longitude=Decimal("-6.260300"),
    )
    listing = RetailerProduct(
        product=product,
        retailer=retailer,
        retailer_sku="console-1",
        product_url="https://example.com/console",
        current_price=Decimal("499.99"),
        currency="EUR",
        availability_status="in_stock",
        last_checked_at=datetime.now(UTC),
        price_history=[PriceHistory(price=Decimal("499.99"))],
        stock_history=[
            StockHistory(availability_status="in_stock"),
            StockHistory(store=store, availability_status="out_of_stock", quantity=0),
        ],
    )
    session.add(listing)
    session.commit()
    session.expire_all()

    saved = session.get(RetailerProduct, listing.id)
    assert saved.product.retailer_products == [saved]
    assert saved.retailer.stores[0].stock_history[0].quantity == 0
    assert saved.current_price == Decimal("499.99")
    assert saved.price_history[0].price == Decimal("499.99")
    assert any(
        item.store is None and item.quantity is None for item in saved.stock_history
    )


def test_sku_unique_per_retailer_and_listing_foreign_keys(session):
    from retail_scraper_backend.models import Product, Retailer, RetailerProduct

    product = Product(name="Console")
    retailer = Retailer(name="Retailer", website="https://example.com")
    other_retailer = Retailer(name="Other", website="https://other.example.com")
    values = {
        "product": product,
        "retailer_sku": "shared-sku",
        "product_url": "https://example.com/console",
        "current_price": Decimal("12.34"),
        "currency": "EUR",
        "availability_status": "unknown",
        "last_checked_at": datetime.now(UTC),
    }
    session.add_all(
        [
            RetailerProduct(retailer=retailer, **values),
            RetailerProduct(retailer=other_retailer, **values),
        ]
    )
    session.commit()

    session.add(RetailerProduct(retailer=retailer, **values))
    with pytest.raises(IntegrityError):
        session.flush()
    session.rollback()

    invalid_values = {key: value for key, value in values.items() if key != "product"}
    invalid_values["retailer_sku"] = "missing-product"
    session.add(
        RetailerProduct(
            product_id=999999,
            retailer_id=retailer.id,
            **invalid_values,
        )
    )
    with pytest.raises(IntegrityError):
        session.flush()
