from sqlalchemy import select
from sqlalchemy.orm import Session

from retail_scraper_backend.models import Product


def list_products(
    db: Session, *, query: str | None, offset: int, limit: int
) -> list[Product]:
    statement = select(Product).order_by(Product.id).offset(offset).limit(limit)
    if query is not None:
        statement = statement.where(Product.name.icontains(query, autoescape=True))
    return list(db.scalars(statement))


def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)
