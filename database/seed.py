from decimal import Decimal
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Category, Product


def seed_data():

    categories = ["Soaps", "Lip Balm", "Serum", "Oils"]

    products = [
        ("Neem Soap", "SOAP001", "Soaps", "120.00", 50),
        ("Rose Soap", "SOAP002", "Soaps", "150.00", 40),
        ("Aloe Vera Soap", "SOAP003", "Soaps", "130.00", 30),
        ("Strawberry Lip Balm", "LIP001", "Lip Balm", "199.00", 40),
        ("Natural Lip Balm", "LIP002", "Lip Balm", "179.00", 50),
        ("Vitamin C Serum", "SER001", "Serum", "499.00", 25),
        ("Hair Serum", "SER002", "Serum", "399.00", 30),
        ("Herbal Hair Oil", "OIL001", "Oils", "349.00", 40),
        ("Face Oil", "OIL002", "Oils", "449.00", 25),
        ("Body Oil", "OIL003", "Oils", "399.00", 30),
    ]

    with SessionLocal.begin() as db:

        category_map = {}

        for name in categories:

            category = db.scalar(
                select(Category).where(Category.name == name)
            )

            if category is None:
                category = Category(name=name)
                db.add(category)
                db.flush()

            category_map[name] = category.id

        for name, sku, category, price, stock in products:

            existing = db.scalar(
                select(Product).where(Product.sku == sku)
            )

            if existing is None:
                db.add(Product(
                    name=name,
                    sku=sku,
                    category_id=category_map[category],
                    price=Decimal(price),
                    stock_quantity=stock,
                    is_active=True
                ))

    print("Sample data inserted successfully!")


if __name__ == "__main__":
    seed_data()