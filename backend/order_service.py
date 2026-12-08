from uuid import uuid4
from decimal import Decimal
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (
    Cart, CartItem, Product, Order, OrderItem
)


def checkout(session_id: str):

    with SessionLocal.begin() as db:

        cart = db.scalar(
            select(Cart).where(
                Cart.session_id == session_id
            )
        )

        if cart is None:
            raise ValueError("Cart is empty")

        # Lock products in a consistent order
        product_ids = select(CartItem.product_id).where(
            CartItem.cart_id == cart.id
        )

        products = db.scalars(
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        ).all()

        product_map = {p.id: p for p in products}

        # Lock cart
        db.scalar(
            select(Cart)
            .where(Cart.id == cart.id)
            .with_for_update()
        )

        items = db.scalars(
            select(CartItem).where(
                CartItem.cart_id == cart.id
            )
        ).all()

        if not items:
            raise ValueError("Cart is empty")

        total = Decimal("0.00")

        # Validate products and stock
        for item in items:

            product = product_map.get(item.product_id)

            if product is None:
                raise ValueError("Cart changed. Please retry")

            if not product.is_active:
                raise ValueError("Product unavailable")

            if item.quantity > product.stock_quantity:
                raise ValueError(
                    f"Insufficient stock: {product.name}"
                )

            total += product.price * item.quantity

        # Create order
        order = Order(
            order_number=f"DL-{uuid4().hex.upper()}",
            session_id=session_id,
            total_amount=total,
            status="PENDING"
        )

        db.add(order)
        db.flush()

        # Create order items and reduce stock
        for item in items:

            product = product_map[item.product_id]

            db.add(OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=item.quantity,
                unit_price=product.price,
                subtotal=product.price * item.quantity
            ))

            product.stock_quantity -= item.quantity

            db.delete(item)

        return {
            "message": "Order created successfully",
            "order_number": order.order_number,
            "total_amount": str(total),
            "status": order.status
        }
def get_orders(session_id: str):

    with SessionLocal() as db:

        orders = db.scalars(
            select(Order)
            .where(Order.session_id == session_id)
            .order_by(Order.id.desc())
        ).all()

        return [
            {
                "order_number": order.order_number,
                "total_amount": str(order.total_amount),
                "status": order.status,
                "created_at": order.created_at.isoformat()
            }
            for order in orders
        ]