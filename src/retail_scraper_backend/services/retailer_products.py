from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from retail_scraper_backend.models import RetailerProduct


def list_retailer_products(
    db: Session,
    *,
    product_id: int | None,
    retailer_id: int | None,
    offset: int,
    limit: int,
) -> list[RetailerProduct]:
    statement = (
        select(RetailerProduct)
        .options(joinedload(RetailerProduct.retailer))
        .order_by(RetailerProduct.id)
        .offset(offset)
        .limit(limit)
    )
    if product_id is not None:
        statement = statement.where(RetailerProduct.product_id == product_id)
    if retailer_id is not None:
        statement = statement.where(RetailerProduct.retailer_id == retailer_id)
    return list(db.scalars(statement))


def get_retailer_product(
    db: Session, retailer_product_id: int
) -> RetailerProduct | None:
    statement = (
        select(RetailerProduct)
        .options(joinedload(RetailerProduct.retailer))
        .where(RetailerProduct.id == retailer_product_id)
    )
    return db.scalar(statement)
