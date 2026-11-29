from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from retail_scraper_backend.database.session import get_db
from retail_scraper_backend.schemas.retailer_product import RetailerProductRead
from retail_scraper_backend.services import retailer_products

router = APIRouter(prefix="/retailer-products", tags=["retailer products"])


@router.get("", response_model=list[RetailerProductRead])
def list_retailer_products(
    db: Annotated[Session, Depends(get_db)],
    product_id: Annotated[int | None, Query(ge=1)] = None,
    retailer_id: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[RetailerProductRead]:
    listings = retailer_products.list_retailer_products(
        db, product_id=product_id, retailer_id=retailer_id, offset=offset, limit=limit
    )
    return [RetailerProductRead.model_validate(listing) for listing in listings]


@router.get("/{retailer_product_id}", response_model=RetailerProductRead)
def get_retailer_product(
    retailer_product_id: Annotated[int, Path(ge=1)],
    db: Annotated[Session, Depends(get_db)],
) -> RetailerProductRead:
    listing = retailer_products.get_retailer_product(db, retailer_product_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Retailer product not found")
    return RetailerProductRead.model_validate(listing)
