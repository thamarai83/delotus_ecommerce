from uuid import uuid4

from backend.cart_service import add_to_cart
from database.connection import SessionLocal
from database.models import Cart, Product
from sqlalchemy import select, delete


def test_cart_service():

    session_id = f"test-{uuid4()}"

    with SessionLocal() as db:
        product_id = db.scalar(
            select(Product.id)
            .where(Product.sku == "SOAP001")
        )

    try:
        # Test 1: Add new product
        result = add_to_cart(session_id, product_id, 1)
        assert result["quantity"] == 1
        print("PASS: New product added")

        # Test 2: Add same product again
        result = add_to_cart(session_id, product_id, 2)
        assert result["quantity"] == 3
        print("PASS: Quantity updated")

        # Test 3: Validate total
        assert result["total"] == "360.00"
        print("PASS: Total amount correct")

        # Test 4: Insufficient stock
        try:
            add_to_cart(session_id, product_id, 10000)
        except ValueError as e:
            assert str(e) == "Insufficient stock"
            print("PASS: Stock validation")
        else:
            raise AssertionError("Stock validation failed")

        # Test 5: Negative quantity
        try:
            add_to_cart(session_id, product_id, -1)
        except ValueError as e:
            assert str(e) == "Quantity must be greater than zero"
            print("PASS: Negative quantity rejected")
        else:
            raise AssertionError("Quantity validation failed")

    finally:
        # Clean up test data
        with SessionLocal.begin() as db:
            db.execute(
                delete(Cart).where(
                    Cart.session_id == session_id
                )
            )


if __name__ == "__main__":
    test_cart_service()