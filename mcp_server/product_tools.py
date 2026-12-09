from decimal import Decimal
import os
from typing import Any

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")


FALLBACK_PRODUCTS = [
    {"id": 1, "name": "Neem Soap", "sku": "SOAP001", "category": "Soaps", "description": None, "ingredients": None, "usage_instructions": None, "price": "120.00", "stock_quantity": 50, "image_url": None, "is_active": True},
    {"id": 2, "name": "Rose Soap", "sku": "SOAP002", "category": "Soaps", "description": None, "ingredients": None, "usage_instructions": None, "price": "150.00", "stock_quantity": 40, "image_url": None, "is_active": True},
    {"id": 3, "name": "Aloe Vera Soap", "sku": "SOAP003", "category": "Soaps", "description": None, "ingredients": None, "usage_instructions": None, "price": "130.00", "stock_quantity": 30, "image_url": None, "is_active": True},
    {"id": 4, "name": "Strawberry Lip Balm", "sku": "LIP001", "category": "Lip Balm", "description": None, "ingredients": None, "usage_instructions": None, "price": "199.00", "stock_quantity": 40, "image_url": None, "is_active": True},
    {"id": 5, "name": "Natural Lip Balm", "sku": "LIP002", "category": "Lip Balm", "description": None, "ingredients": None, "usage_instructions": None, "price": "179.00", "stock_quantity": 50, "image_url": None, "is_active": True},
    {"id": 6, "name": "Vitamin C Serum", "sku": "SER001", "category": "Serum", "description": None, "ingredients": None, "usage_instructions": None, "price": "499.00", "stock_quantity": 25, "image_url": None, "is_active": True},
    {"id": 7, "name": "Hair Serum", "sku": "SER002", "category": "Serum", "description": None, "ingredients": None, "usage_instructions": None, "price": "399.00", "stock_quantity": 30, "image_url": None, "is_active": True},
    {"id": 8, "name": "Herbal Hair Oil", "sku": "OIL001", "category": "Oils", "description": None, "ingredients": None, "usage_instructions": None, "price": "349.00", "stock_quantity": 40, "image_url": None, "is_active": True},
    {"id": 9, "name": "Face Oil", "sku": "OIL002", "category": "Oils", "description": None, "ingredients": None, "usage_instructions": None, "price": "449.00", "stock_quantity": 25, "image_url": None, "is_active": True},
    {"id": 10, "name": "Body Oil", "sku": "OIL003", "category": "Oils", "description": None, "ingredients": None, "usage_instructions": None, "price": "399.00", "stock_quantity": 30, "image_url": None, "is_active": True},
]


def _fallback_catalog() -> list[dict[str, Any]]:
    return [dict(product) for product in FALLBACK_PRODUCTS]


def _load_catalog() -> list[dict[str, Any]]:
    try:
        from sqlalchemy import select

        from database.connection import SessionLocal
        from database.models import Category, Product

        with SessionLocal() as db:
            statement = (
                select(Product, Category.name)
                .join(Category, Product.category_id == Category.id)
                .where(Product.is_active.is_(True))
                .order_by(Product.id)
            )
            rows = []
            for product, category_name in db.execute(statement).all():
                rows.append({
                    "id": product.id,
                    "name": product.name,
                    "sku": product.sku,
                    "category": category_name,
                    "description": product.description,
                    "ingredients": product.ingredients,
                    "usage_instructions": product.usage_instructions,
                    "price": f"{Decimal(str(product.price)):.2f}",
                    "stock_quantity": product.stock_quantity,
                    "image_url": product.image_url,
                    "is_active": product.is_active,
                })
            return rows
    except Exception:
        return _fallback_catalog()


def search_products(query: str, limit: int = 10) -> list[dict[str, Any]]:
    query = query.strip().lower()
    limit = max(1, min(limit, 50))
    if not query:
        return []

    return [
        dict(product)
        for product in _load_catalog()
        if (
            query in product["name"].lower()
            or query in product["sku"].lower()
            or query in product["category"].lower()
        )
    ][:limit]


def get_product_details(product_id: int) -> dict[str, Any] | None:
    for product in _load_catalog():
        if product["id"] == product_id:
            return dict(product)
    return None


def check_stock(product_id: int) -> dict[str, Any] | None:
    for product in _load_catalog():
        if product["id"] == product_id:
            return {
                "product_id": product["id"],
                "name": product["name"],
                "stock_quantity": product["stock_quantity"],
                "in_stock": product["stock_quantity"] > 0,
            }
    return None


def get_product_price(product_id: int) -> dict[str, Any] | None:
    for product in _load_catalog():
        if product["id"] == product_id:
            return {
                "product_id": product["id"],
                "name": product["name"],
                "price": product["price"],
            }
    return None


def list_categories() -> list[dict[str, Any]]:
    category_names = sorted({
        product["category"]
        for product in _load_catalog()
    })
    return [
        {
            "id": index,
            "name": name,
            "description": None,
        }
        for index, name in enumerate(category_names, start=1)
    ]
