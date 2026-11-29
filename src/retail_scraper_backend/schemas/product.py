from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    brand: str | None
    model_number: str | None
    ean: str | None
    image_url: str | None
    created_at: datetime
    updated_at: datetime
