from pathlib import Path
from openpyxl import Workbook
from sqlalchemy import select
from database.connection import SessionLocal
from database.models import Cart, CartItem, Product
from threading import Lock
from uuid import uuid4
from hashlib import sha256
EXCEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "data" / "cart_details.xlsx"
)

export_lock = Lock()


def export_cart_to_excel(session_id: str):

    session_hash = sha256(session_id.encode()).hexdigest()

    excel_path = EXCEL_PATH.parent / "carts" / (
        f"cart_{session_hash}.xlsx"
    )

    with export_lock:

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Shopping Cart"

        sheet.append([
            "Cart ID",
            "Product ID",
            "Product Name",
            "Price",
            "Quantity",
            "Subtotal"
        ])

        with SessionLocal() as db:

            statement = (
                select(Cart.id, CartItem, Product)
                .join(CartItem, CartItem.cart_id == Cart.id)
                .join(Product, Product.id == CartItem.product_id)
                .where(Cart.session_id == session_id)                
                .order_by(Cart.id, Product.id)
            )

            for cart_id, item, product in db.execute(statement):

                sheet.append([
                    cart_id,
                    product.id,
                    product.name,
                    product.price,
                    item.quantity,
                    product.price * item.quantity
                ])

        excel_path.parent.mkdir(parents=True, exist_ok=True)

        temp_path = excel_path.with_name(
            f"cart_{uuid4().hex}.xlsx"
        )

        try:
            workbook.save(temp_path)
            temp_path.replace(excel_path)
        finally:
            temp_path.unlink(missing_ok=True)

        print("Excel exported successfully")