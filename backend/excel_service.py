from pathlib import Path
from openpyxl import Workbook
from sqlalchemy import select
from database.connection import SessionLocal
from database.models import Cart, CartItem, Product, Order, OrderItem
from threading import Lock
from uuid import uuid4
from hashlib import sha256
from backend.excel_safety import safe_excel_text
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


def export_orders_to_excel(session_id: str) -> Path:
    session_hash = sha256(session_id.encode()).hexdigest()
    excel_path = (
        EXCEL_PATH.parent
        / "orders"
        / f"orders_{session_hash}.xlsx"
    )

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "My Orders"
    sheet.append([
        "Order Number",
        "Date",
        "Status",
        "Product",
        "Quantity",
        "Unit Price",
        "Subtotal",
        "Order Total",
    ])

    with SessionLocal() as db:
        statement = (
            select(Order, OrderItem)
            .join(OrderItem, OrderItem.order_id == Order.id)
            .where(Order.session_id == session_id)
            .order_by(Order.created_at.desc(), OrderItem.id)
        )
        rows = db.execute(statement).all()
        for order, item in rows:
            sheet.append([
                safe_excel_text(order.order_number),
                order.created_at.isoformat(),
                safe_excel_text(order.status),
                safe_excel_text(item.product_name),
                item.quantity,
                item.unit_price,
                item.subtotal,
                order.total_amount,
            ])

    excel_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = excel_path.with_name(f"orders_{uuid4().hex}.xlsx")
    try:
        workbook.save(temp_path)
        temp_path.replace(excel_path)
    finally:
        temp_path.unlink(missing_ok=True)
    return excel_path