from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from retail_scraper_backend.database.session import get_db
from retail_scraper_backend.schemas.product import ProductRead
from retail_scraper_backend.services import products

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductRead])
def list_products(
    db: Annotated[Session, Depends(get_db)],
    q: Annotated[str | None, Query(min_length=1, max_length=255)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[ProductRead]:
    return [
        ProductRead.model_validate(product)
        for product in products.list_products(db, query=q, offset=offset, limit=limit)
    ]


@router.get("/{product_id}", response_model=ProductRead)
def get_product(
    product_id: Annotated[int, Path(ge=1)], db: Annotated[Session, Depends(get_db)]
) -> ProductRead:
    product = products.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductRead.model_validate(product)
