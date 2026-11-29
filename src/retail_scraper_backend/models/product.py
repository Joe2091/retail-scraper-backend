from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.retailer_product import RetailerProduct


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)

    model_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    ean: Mapped[str | None] = mapped_column(
        String(14),
        unique=True,
        nullable=True,
    )

    image_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    retailer_products: Mapped[list[RetailerProduct]] = relationship(
        back_populates="product"
    )
