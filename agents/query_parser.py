import re
from enum import Enum

from pydantic import BaseModel, Field


class QueryIntent(str, Enum):
    PRODUCT_SEARCH = "product_search"
    CART_COMMAND = "cart_command"
    ORDER_QUERY = "order_query"
    SUPPORT_QUERY = "support_query"
    UNKNOWN = "unknown"


class CartAction(str, Enum):
    ADD = "add"
    UPDATE = "update"
    REMOVE = "remove"
    VIEW = "view"
    NONE = "none"


class TypedQuery(BaseModel):
    intent: QueryIntent
    cart_action: CartAction = CartAction.NONE
    language: str = "en"
    product_name: str | None = None
    category: str | None = None
    max_price: int | None = None
    quantity: int | None = None
    confidence: float = Field(ge=0.0, le=1.0)


TAMIL_PATTERN = re.compile(r"[஀-௿]")


def extract_query_intent(query: str) -> TypedQuery:
    text = query.strip()
    lower = text.lower()
    language = "ta" if TAMIL_PATTERN.search(text) else "en"

    if any(word in lower for word in (
        "policy", "refund", "return", "shipping", "customer support",
        "contact", "பாலிசி", "திருப்பி",
    )):
        return TypedQuery(
            intent=QueryIntent.SUPPORT_QUERY,
            language=language,
            confidence=0.95,
        )

    cart_action = CartAction.NONE
    cart_match = False
    if re.search(r"\b(update|remove|add|show|view)\b", lower) or any(
        word in lower for word in ("cart", "கார்ட்", "சேர்", "நீக்கு")
    ):
        cart_match = True
    if cart_match:
        if re.search(r"\b(update|quantity)\b", lower):
            cart_action = CartAction.UPDATE
        elif re.search(r"\bremove\b|\bநீக்கு\b", lower):
            cart_action = CartAction.REMOVE
        elif re.search(r"\badd\b|\bசேர்\b", lower):
            cart_action = CartAction.ADD
        elif re.search(r"\b(show|view)\b|\bcart\b|\bகார்ட்\b", lower):
            cart_action = CartAction.VIEW

        quantity_match = re.search(r"(?:add\s+)?(\d+)\s+([A-Za-z ]+)", text, re.I)
        quantity = int(quantity_match.group(1)) if quantity_match else None
        update_quantity = re.search(
            r"(?:quantity\s+to|எண்ணிக்கை)\s*(\d+)",
            text,
            re.I,
        )
        if update_quantity:
            quantity = int(update_quantity.group(1))

        product_name = None
        name_match = re.search(
            r"(?:add\s+(?:\d+\s+)?)"
            r"(.+?)(?:\s+quantity\s+to\s+\d+)?$",
            text,
            re.I,
        )
        remove_match = re.search(r"^remove\s+(.+)$", text, re.I)
        update_match = re.search(
            r"^update\s+(.+?)\s+quantity\s+to\s+\d+$",
            text,
            re.I,
        )
        if remove_match:
            product_name = remove_match.group(1).strip()
        elif update_match:
            product_name = update_match.group(1).strip()
        elif cart_action == CartAction.ADD and name_match:
            product_name = name_match.group(1).strip()

        return TypedQuery(
            intent=QueryIntent.CART_COMMAND,
            cart_action=cart_action,
            language=language,
            product_name=product_name,
            quantity=quantity,
            confidence=0.92,
        )

    if any(word in lower for word in (
        "order", "delivery", "tracking", "ஆர்டர்", "டெலிவரி",
    )):
        return TypedQuery(
            intent=QueryIntent.ORDER_QUERY,
            language=language,
            confidence=0.95,
        )

    max_price_match = re.search(
        r"(?:under|below|less than|விலை)\s*[₹$]?\s*(\d+(?:,\d+)*)",
        lower,
    )
    max_price = None
    if max_price_match:
        max_price = int(max_price_match.group(1).replace(",", ""))

    category = None
    for candidate in ("soap", "lip balm", "serum", "oil"):
        if candidate in lower:
            category = {
                "lip balm": "Lip Balm",
                "soap": "Soaps",
                "serum": "Serum",
                "oil": "Oils",
            }[candidate]
            break

    if (
        max_price is not None
        or category is not None
        or any(word in lower for word in (
            "product", "recommend", "skin", "hair",
            "சோப்", "எண்ணெய்",
        ))
    ):
        return TypedQuery(
            intent=QueryIntent.PRODUCT_SEARCH,
            language=language,
            category=category,
            max_price=max_price,
            confidence=0.9,
        )

    return TypedQuery(
        intent=QueryIntent.UNKNOWN,
        language=language,
        confidence=0.5,
    )
