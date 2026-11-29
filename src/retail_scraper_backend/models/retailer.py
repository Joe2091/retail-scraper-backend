from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.retailer_product import RetailerProduct
    from retail_scraper_backend.models.store import Store


class Retailer(Base):
    __tablename__ = "retailers"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    website: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    retailer_products: Mapped[list[RetailerProduct]] = relationship(
        back_populates="retailer"
    )
    stores: Mapped[list[Store]] = relationship(back_populates="retailer")