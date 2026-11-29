from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class RetailerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    website: str


class RetailerProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    retailer_id: int
    retailer_sku: str
    product_url: str
    current_price: Decimal
    currency: str
    availability_status: str
    last_checked_at: datetime
    retailer: RetailerRead
