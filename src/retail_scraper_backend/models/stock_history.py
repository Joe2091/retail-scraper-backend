from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.retailer_product import RetailerProduct
    from retail_scraper_backend.models.store import Store


class StockHistory(Base):
    __tablename__ = "stock_history"
    __table_args__ = (
        Index(
            "ix_stock_history_listing_recorded", "retailer_product_id", "recorded_at"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    retailer_product_id: Mapped[int] = mapped_column(ForeignKey("retailer_products.id"))
    store_id: Mapped[int | None] = mapped_column(ForeignKey("stores.id"), index=True)
    availability_status: Mapped[str] = mapped_column(String(50), nullable=False)
    quantity: Mapped[int | None] = mapped_column(nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    retailer_product: Mapped[RetailerProduct] = relationship(
        back_populates="stock_history"
    )
    store: Mapped[Store | None] = relationship(back_populates="stock_history")
