import os
import httpx
from dotenv import load_dotenv
from backend.security import sign_session
load_dotenv()

API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = os.getenv("API_PORT", "8001")

BASE_URL = f"http://{API_HOST}:{API_PORT}"
INTERNAL_API_KEY = os.environ["INTERNAL_API_KEY"]

HEADERS = {
    "X-API-Key": INTERNAL_API_KEY
}
def session_headers(session_id):
    return {
        **HEADERS,
        "X-Session-ID": session_id,
        "X-Session-Signature": sign_session(session_id)
    }
def get_products():
    response = httpx.get(
        f"{BASE_URL}/api/products/",
        headers=HEADERS,
        timeout=10.0
    )

    response.raise_for_status()

    return response.json()
def add_product_to_cart(session_id, product_id, quantity=1):

    response = httpx.post(
        f"{BASE_URL}/api/cart/add",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "product_id": product_id,
            "quantity": quantity
        },
        timeout=10.0
    )

    response.raise_for_status()
    return response.json()


def get_cart(session_id):

    response = httpx.get(
        f"{BASE_URL}/api/cart/{session_id}",
        headers=session_headers(session_id),
        timeout=10.0
    )

    response.raise_for_status()
    return response.json()
def update_cart_quantity(session_id, product_id, quantity):

    response = httpx.put(
        f"{BASE_URL}/api/cart/update",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "product_id": product_id,
            "quantity": quantity
        },
        timeout=10.0
    )

    response.raise_for_status()
    return response.json()
def remove_product_from_cart(session_id, product_id):

    response = httpx.delete(
        f"{BASE_URL}/api/cart/{session_id}/{product_id}",
        headers=session_headers(session_id),
        timeout=10.0
    )

    response.raise_for_status()

    return response.json()
def prepare_checkout(session_id):

    response = httpx.post(
        f"{BASE_URL}/api/orders/prepare",
        headers=session_headers(session_id),
        json={
            "session_id": session_id
        },
        timeout=15.0
    )

    response.raise_for_status()
    return response.json()


def approve_checkout(session_id, approval_token):

    response = httpx.post(
        f"{BASE_URL}/api/orders/approve",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "approval_token": approval_token
        },
        timeout=15.0
    )

    response.raise_for_status()
    return response.json()


def place_order(session_id, approval_token):

    response = httpx.post(
        f"{BASE_URL}/api/orders/checkout",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "approval_token": approval_token
        },
        timeout=15.0
    )

    response.raise_for_status()

    return response.json()
def get_order_history(session_id):

    response = httpx.get(
        f"{BASE_URL}/api/orders/history/{session_id}",
        headers=session_headers(session_id),
        timeout=10.0
    )

    response.raise_for_status()

    return response.json()


def create_support_ticket(session_id, customer_query):
    response = httpx.post(
        f"{BASE_URL}/api/support/tickets",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "customer_query": customer_query,
        },
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


def draft_support_email(session_id, ticket_number, customer_query):
    response = httpx.post(
        f"{BASE_URL}/api/support/gmail/draft",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "ticket_number": ticket_number,
            "customer_query": customer_query,
        },
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


def send_support_email(
    session_id,
    ticket_number,
    customer_query,
    recipient,
    approved,
):
    response = httpx.post(
        f"{BASE_URL}/api/support/gmail/send",
        headers=session_headers(session_id),
        json={
            "session_id": session_id,
            "ticket_number": ticket_number,
            "customer_query": customer_query,
            "recipient": recipient,
            "approved": approved,
        },
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()