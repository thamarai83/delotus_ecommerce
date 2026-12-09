import sys
import os
import hashlib
import json
from pathlib import Path

import httpx

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")

from mcp.server.fastmcp import FastMCP

from mcp_server.product_tools import (
    check_stock,
    get_product_details,
    get_product_price,
    list_categories,
    search_products,
)

mcp = FastMCP(
    "De Lotus Product Catalog",
    instructions="Read-only product catalog tools for De Lotus Cosmetics.",
)


@mcp.tool()
def search_catalog(query: str, limit: int = 10) -> list[dict]:
    """Search active products by name, SKU or category."""
    return search_products(query=query, limit=limit)


@mcp.tool()
def product_details(product_id: int) -> dict | None:
    """Get verified details for one active product."""
    return get_product_details(product_id)


@mcp.tool()
def stock_status(product_id: int) -> dict | None:
    """Check the current stock status for one active product."""
    return check_stock(product_id)


@mcp.tool()
def product_price(product_id: int) -> dict | None:
    """Get the current INR price for one active product."""
    return get_product_price(product_id)


@mcp.tool()
def catalog_categories() -> list[dict]:
    """List available product categories."""
    return list_categories()


def _cart_context() -> tuple[str, str, str, str]:
    session_id = os.getenv("DE_LOTUS_SESSION_ID")
    signature = os.getenv("DE_LOTUS_SESSION_SIGNATURE")
    api_key = os.getenv("INTERNAL_API_KEY")
    api_host = os.getenv("API_HOST", "127.0.0.1")
    api_port = os.getenv("API_PORT", "8001")
    if not session_id or not signature or not api_key:
        raise RuntimeError("Trusted cart session context is missing")
    base_url = f"http://{api_host}:{api_port}"
    headers = {
        "X-API-Key": api_key,
        "X-Session-ID": session_id,
        "X-Session-Signature": signature,
    }
    return session_id, base_url, headers, api_key


def _idempotency_key(
    session_id: str,
    operation: str,
    payload: dict,
) -> str:
    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    )
    raw = f"{session_id}:{operation}:{serialized}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _resolve_product(product_name: str) -> dict:
    session_id, base_url, headers, _ = _cart_context()
    response = httpx.get(
        f"{base_url}/api/products/",
        headers=headers,
        timeout=10.0,
    )
    response.raise_for_status()
    products = response.json()
    normalized = product_name.strip().lower()
    exact = [
        product
        for product in products
        if product["name"].strip().lower() == normalized
    ]
    if len(exact) == 1:
        return exact[0]

    singular = normalized[:-1] if normalized.endswith("s") else normalized
    singular_matches = [
        product
        for product in products
        if product["name"].strip().lower() == singular
    ]
    if len(exact) == 0 and len(singular_matches) == 1:
        return singular_matches[0]
    if len(exact) + len(singular_matches) == 0:
        raise ValueError("No exact active product match")
    raise ValueError("Multiple or ambiguous product matches")


@mcp.tool()
def get_cart() -> dict:
    """Retrieve the current trusted customer's cart."""
    session_id, base_url, headers, _ = _cart_context()
    response = httpx.get(
        f"{base_url}/api/cart/{session_id}",
        headers=headers,
        timeout=10.0,
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def add_to_cart(product_name: str, quantity: int = 1) -> dict:
    """Add one exact active product to the trusted customer's cart."""
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    session_id, base_url, headers, _ = _cart_context()
    product = _resolve_product(product_name)
    if product["stock_quantity"] < quantity:
        raise ValueError("Insufficient stock")
    payload = {"product_id": product["id"], "quantity": quantity}
    mutation_headers = {
        **headers,
        "Idempotency-Key": _idempotency_key(session_id, "add", payload),
    }
    response = httpx.post(
        f"{base_url}/api/cart/add",
        headers=mutation_headers,
        json={"session_id": session_id, **payload},
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def update_cart_quantity(product_name: str, quantity: int) -> dict:
    """Update one exact cart item's quantity for the trusted customer."""
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    session_id, base_url, headers, _ = _cart_context()
    product = _resolve_product(product_name)
    payload = {"product_id": product["id"], "quantity": quantity}
    mutation_headers = {
        **headers,
        "Idempotency-Key": _idempotency_key(session_id, "update", payload),
    }
    response = httpx.put(
        f"{base_url}/api/cart/update",
        headers=mutation_headers,
        json={"session_id": session_id, **payload},
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def remove_from_cart(product_name: str) -> dict:
    """Remove one exact product from the trusted customer's cart."""
    session_id, base_url, headers, _ = _cart_context()
    product = _resolve_product(product_name)
    payload = {"product_id": product["id"]}
    mutation_headers = {
        **headers,
        "Idempotency-Key": _idempotency_key(session_id, "remove", payload),
    }
    response = httpx.delete(
        f"{base_url}/api/cart/{session_id}/{product['id']}",
        headers=mutation_headers,
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


@mcp.resource("catalog://categories")
def categories_resource() -> str:
    """Read-only resource exposing the current category catalog."""
    return str(list_categories())


@mcp.prompt()
def find_products(query: str) -> str:
    """Create a catalog search request without modifying cart state."""
    return (
        "Search the De Lotus Cosmetics catalog for: "
        f"{query}\n"
        "Use only verified active catalog results and do not add anything to a cart."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
