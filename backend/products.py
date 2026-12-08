from fastapi import APIRouter
from sqlalchemy import select
from pydantic import BaseModel
from decimal import Decimal

from database.connection import SessionLocal
from database.models import Product, Category

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    category: str
    price: Decimal
    stock_quantity: int
    image_url: str | None = None


@router.get("/", response_model=list[ProductResponse])
def get_products():

    with SessionLocal() as db:

        statement = (
            select(Product, Category.name)
            .join(Category, Product.category_id == Category.id)
            .where(Product.is_active.is_(True))
            .order_by(Product.id)
        )

        results = db.execute(statement).all()

        return [
            ProductResponse(
                id=product.id,
                name=product.name,
                sku=product.sku,
                category=category_name,
                price=product.price,
                stock_quantity=product.stock_quantity,
                image_url=product.image_url
            )
            for product, category_name in results
        ]