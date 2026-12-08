from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from database.connection import SessionLocal
from database.models import Cart, CartItem, Product


def add_to_cart(session_id: str, product_id: int, quantity: int = 1):

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    with SessionLocal.begin() as db:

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

        return {
            "message": "Product added to cart",
            "product_name": product.name,
            "quantity": new_quantity,
            "total": str(product.price * new_quantity)
        }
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
    quantity: int
):

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    with SessionLocal.begin() as db:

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

        return {
            "message": "Quantity updated successfully",
            "quantity": quantity,
            "subtotal": str(product.price * quantity)
        }
def remove_from_cart(session_id: str, product_id: int):

    with SessionLocal.begin() as db:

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

        return {
            "message": "Product removed successfully",
            "product_id": product_id
        }
    