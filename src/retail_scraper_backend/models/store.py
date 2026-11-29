from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from retail_scraper_backend.database.connection import Base

if TYPE_CHECKING:
    from retail_scraper_backend.models.retailer import Retailer
    from retail_scraper_backend.models.stock_history import StockHistory


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True)
    retailer_id: Mapped[int] = mapped_column(ForeignKey("retailers.id"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    eircode: Mapped[str] = mapped_column(String(10), nullable=False)
    latitude: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)
    longitude: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)

    retailer: Mapped[Retailer] = relationship(back_populates="stores")
    stock_history: Mapped[list[StockHistory]] = relationship(back_populates="store")
