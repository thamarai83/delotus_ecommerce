from uuid import uuid4
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (
    Cart, CartItem, Product, Order, OrderItem, OrderApproval
)


def _cart_snapshot(db, session_id: str):
    cart = db.scalar(
        select(Cart).where(Cart.session_id == session_id)
    )
    if cart is None:
        raise ValueError("Cart is empty")

    items = db.scalars(
        select(CartItem)
        .where(CartItem.cart_id == cart.id)
        .order_by(CartItem.product_id)
    ).all()
    if not items:
        raise ValueError("Cart is empty")

    snapshot = []
    total = Decimal("0.00")
    for item in items:
        product = db.scalar(
            select(Product).where(Product.id == item.product_id)
        )
        if product is None or not product.is_active:
            raise ValueError("Cart changed. Please retry")
        if item.quantity > product.stock_quantity:
            raise ValueError(f"Insufficient stock: {product.name}")
        subtotal = product.price * item.quantity
        snapshot.append({
            "product_id": product.id,
            "quantity": item.quantity,
            "unit_price": f"{product.price:.2f}",
        })
        total += subtotal
    return snapshot, total


def prepare_checkout(session_id: str, ttl_minutes: int = 10):
    with SessionLocal.begin() as db:
        snapshot, total = _cart_snapshot(db, session_id)
        token = uuid4().hex
        approval = OrderApproval(
            approval_token=token,
            session_id=session_id,
            cart_snapshot=snapshot,
            total_amount=total,
            expires_at=datetime.now(timezone.utc) + timedelta(
                minutes=ttl_minutes
            ),
            status="PENDING",
        )
        db.add(approval)
        db.flush()
        return {
            "approval_token": token,
            "session_id": session_id,
            "cart_snapshot": snapshot,
            "total_amount": f"{total:.2f}",
            "expires_at": approval.expires_at.isoformat(),
        }


def approve_checkout(session_id: str, approval_token: str):
    with SessionLocal.begin() as db:
        approval = db.scalar(
            select(OrderApproval).where(
                OrderApproval.approval_token == approval_token
            )
        )
        if approval is None or approval.session_id != session_id:
            raise ValueError("Invalid checkout approval")
        if approval.status != "PENDING":
            raise ValueError("Checkout approval is not pending")
        if approval.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Checkout approval has expired")

        snapshot, total = _cart_snapshot(db, session_id)
        if approval.cart_snapshot != snapshot:
            raise ValueError("Cart changed since approval")
        if Decimal(str(approval.total_amount)) != total:
            raise ValueError("Cart total changed since approval")

        approval.status = "APPROVED"
        approval.approved_at = datetime.now(timezone.utc)
        return {
            "approval_token": approval.approval_token,
            "status": approval.status,
            "total_amount": f"{total:.2f}",
        }


def checkout(session_id: str, approval_token: str | None = None):

    with SessionLocal.begin() as db:
        if not approval_token:
            raise ValueError("Explicit checkout approval required")

        approval = db.scalar(
            select(OrderApproval).where(
                OrderApproval.approval_token == approval_token
            )
        )
        if (
            approval is None
            or approval.session_id != session_id
            or approval.status != "APPROVED"
        ):
            raise ValueError("Valid checkout approval required")
        if approval.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Checkout approval has expired")
        if approval.used_at is not None:
            raise ValueError("Checkout approval has already been used")

        snapshot, total = _cart_snapshot(db, session_id)
        if approval.cart_snapshot != snapshot:
            raise ValueError("Cart changed since approval")
        if Decimal(str(approval.total_amount)) != total:
            raise ValueError("Cart total changed since approval")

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

        approval.status = "USED"
        approval.used_at = datetime.now(timezone.utc)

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