import hashlib
import json
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from database.connection import SessionLocal
from database.models import Cart, CartItem, CartMutation, Product


def _payload_hash(payload: dict) -> str:
    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _get_cached_mutation(
    db,
    idempotency_key: str,
    session_id: str,
    operation: str,
    payload: dict,
):
    mutation = db.scalar(
        select(CartMutation).where(
            CartMutation.idempotency_key == idempotency_key
        )
    )
    if mutation is None:
        return None

    if (
        mutation.session_id != session_id
        or mutation.operation != operation
        or mutation.payload_hash != _payload_hash(payload)
    ):
        raise ValueError("Idempotency key conflict")

    return dict(mutation.result_json)


def _store_mutation(
    db,
    idempotency_key: str,
    session_id: str,
    operation: str,
    payload: dict,
    result: dict,
) -> None:
    db.add(CartMutation(
        idempotency_key=idempotency_key,
        session_id=session_id,
        operation=operation,
        payload_hash=_payload_hash(payload),
        result_json=result,
    ))


def add_to_cart(
    session_id: str,
    product_id: int,
    quantity: int = 1,
    idempotency_key: str | None = None,
):

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    idempotency_key = idempotency_key or uuid4().hex
    payload = {
        "product_id": product_id,
        "quantity": quantity,
    }

    with SessionLocal.begin() as db:
        cached = _get_cached_mutation(
            db,
            idempotency_key,
            session_id,
            "add",
            payload,
        )
        if cached is not None:
            return cached

        product = db.scalar(
            select(Product)
            .where(
                Product.id == product_id,
                Product.is_active.is_(True)
            )
            .with_for_update()
        )

        if product is None:
            raise ValueError("Product not found")

        # Create cart if it does not exist
        db.execute(
            insert(Cart)
            .values(session_id=session_id)
            .on_conflict_do_nothing(
                index_elements=["session_id"]
            )
        )

        cart = db.scalar(
            select(Cart)
            .where(Cart.session_id == session_id)
            .with_for_update()
        )

        item = db.scalar(
            select(CartItem).where(
                CartItem.cart_id == cart.id,
                CartItem.product_id == product_id
            )
        )

        existing_quantity = item.quantity if item else 0
        new_quantity = existing_quantity + quantity

        if new_quantity > product.stock_quantity:
            raise ValueError("Insufficient stock")

        if item:
            item.quantity = new_quantity
        else:
            item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity
            )
            db.add(item)

        result = {
            "message": "Product added to cart",
            "product_name": product.name,
            "quantity": new_quantity,
            "total": str(product.price * new_quantity)
        }
        _store_mutation(
            db,
            idempotency_key,
            session_id,
            "add",
            payload,
            result,
        )
        return result
def get_cart(session_id: str):

    with SessionLocal() as db:

        cart = db.scalar(
            select(Cart).where(
                Cart.session_id == session_id
            )
        )

        if cart is None:
            return {
                "items": [],
                "total_quantity": 0,
                "grand_total": "0.00"
            }

        items = []
        grand_total = 0
        total_quantity = 0

        for item in cart.items:

            subtotal = item.product.price * item.quantity

            items.append({
                "product_id": item.product_id,
                "product_name": item.product.name,
                "price": str(item.product.price),
                "quantity": item.quantity,
                "subtotal": str(subtotal)
            })

            grand_total += subtotal
            total_quantity += item.quantity

        return {
            "items": items,
            "total_quantity": total_quantity,
            "grand_total": f"{grand_total:.2f}"
        }
def update_cart_quantity(
    session_id: str,
    product_id: int,
    quantity: int,
    idempotency_key: str | None = None,
):

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    idempotency_key = idempotency_key or uuid4().hex
    payload = {
        "product_id": product_id,
        "quantity": quantity,
    }

    with SessionLocal.begin() as db:
        cached = _get_cached_mutation(
            db,
            idempotency_key,
            session_id,
            "update",
            payload,
        )
        if cached is not None:
            return cached

        product = db.scalar(
            select(Product)
            .where(
                Product.id == product_id,
                Product.is_active.is_(True)
            )
            .with_for_update()
        )

        if product is None:
            raise ValueError("Product not found")

        if quantity > product.stock_quantity:
            raise ValueError("Insufficient stock")

        cart = db.scalar(
            select(Cart)
            .where(Cart.session_id == session_id)
            .with_for_update()
        )

        if cart is None:
            raise ValueError("Cart not found")

        item = db.scalar(
            select(CartItem).where(
                CartItem.cart_id == cart.id,
                CartItem.product_id == product_id
            )
        )

        if item is None:
            raise ValueError("Cart item not found")

        item.quantity = quantity

        result = {
            "message": "Quantity updated successfully",
            "quantity": quantity,
            "subtotal": str(product.price * quantity)
        }
        _store_mutation(
            db,
            idempotency_key,
            session_id,
            "update",
            payload,
            result,
        )
        return result


def remove_from_cart(
    session_id: str,
    product_id: int,
    idempotency_key: str | None = None,
):

    idempotency_key = idempotency_key or uuid4().hex
    payload = {
        "product_id": product_id,
    }

    with SessionLocal.begin() as db:
        cached = _get_cached_mutation(
            db,
            idempotency_key,
            session_id,
            "remove",
            payload,
        )
        if cached is not None:
            return cached

        cart = db.scalar(
            select(Cart)
            .where(Cart.session_id == session_id)
            .with_for_update()
        )

        if cart is None:
            raise ValueError("Cart not found")

        item = db.scalar(
            select(CartItem).where(
                CartItem.cart_id == cart.id,
                CartItem.product_id == product_id
            )
        )

        if item is None:
            raise ValueError("Cart item not found")

        db.delete(item)

        result = {
            "message": "Product removed successfully",
            "product_id": product_id
        }
        _store_mutation(
            db,
            idempotency_key,
            session_id,
            "remove",
            payload,
            result,
        )
        return result
    