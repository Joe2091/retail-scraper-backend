from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.price_history import PriceHistory
    from retail_scraper_backend.models.product import Product
    from retail_scraper_backend.models.retailer import Retailer
    from retail_scraper_backend.models.stock_history import StockHistory


class RetailerProduct(Base):
    __tablename__ = "retailer_products"
    __table_args__ = (UniqueConstraint("retailer_id", "retailer_sku"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    retailer_id: Mapped[int] = mapped_column(ForeignKey("retailers.id"))
    retailer_sku: Mapped[str] = mapped_column(String(255), nullable=False)
    product_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    current_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    availability_status: Mapped[str] = mapped_column(String(50), nullable=False)
    last_checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    product: Mapped[Product] = relationship(back_populates="retailer_products")
    retailer: Mapped[Retailer] = relationship(back_populates="retailer_products")
    price_history: Mapped[list[PriceHistory]] = relationship(
        back_populates="retailer_product"
    )
    stock_history: Mapped[list[StockHistory]] = relationship(
        back_populates="retailer_product"
    )
