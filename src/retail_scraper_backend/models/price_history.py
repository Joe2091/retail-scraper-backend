from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.retailer_product import RetailerProduct


class PriceHistory(Base):
    __tablename__ = "price_history"
    __table_args__ = (
        Index(
            "ix_price_history_listing_recorded", "retailer_product_id", "recorded_at"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    retailer_product_id: Mapped[int] = mapped_column(ForeignKey("retailer_products.id"))
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    retailer_product: Mapped[RetailerProduct] = relationship(
        back_populates="price_history"
    )
