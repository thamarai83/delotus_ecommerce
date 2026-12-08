import json

from crewai.tools import tool

from frontend.api_client import (
    get_products,
    add_product_to_cart,
    get_cart,
    update_cart_quantity,
    remove_product_from_cart,
    get_order_history
)


def create_ecommerce_tools(session_id: str):

    @tool("Search Products")
    def search_products(query: str) -> str:
        """Search available products by name or category."""

        products = get_products()

        query = query.lower().strip()

        results = [
            product for product in products
            if query in product["name"].lower()
            or query in product["category"].lower()
        ]

        return json.dumps(results, default=str)


    @tool("Add Product to Cart")
    def add_to_cart(product_id: int, quantity: int) -> str:
        """Add a product to the current customer's cart."""

        result = add_product_to_cart(
            session_id,
            product_id,
            quantity
        )

        return json.dumps(result, default=str)


    @tool("View Shopping Cart")
    def view_cart() -> str:
        """Retrieve the current customer's shopping cart."""

        return json.dumps(
            get_cart(session_id),
            default=str
        )


    @tool("Update Cart Quantity")
    def update_quantity(product_id: int, quantity: int) -> str:
        """Update a product quantity in the customer's cart."""

        result = update_cart_quantity(
            session_id,
            product_id,
            quantity
        )

        return json.dumps(result, default=str)


    @tool("Remove Product from Cart")
    def remove_product(product_id: int) -> str:
        """Remove a product from the customer's cart."""

        result = remove_product_from_cart(
            session_id,
            product_id
        )

        return json.dumps(result, default=str)


    @tool("View Order History")
    def view_orders() -> str:
        """Retrieve the current customer's previous orders."""

        return json.dumps(
            get_order_history(session_id),
            default=str
        )


    return {
        "search_products": search_products,
        "add_to_cart": add_to_cart,
        "view_cart": view_cart,
        "update_quantity": update_quantity,
        "remove_product": remove_product,
        "view_orders": view_orders
    }