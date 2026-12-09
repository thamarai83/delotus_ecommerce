import re


def parse_cart_command(text: str) -> dict | None:
    text = text.strip()
    if not text:
        return None

    lower = text.lower()
    if lower in {"show cart", "view cart", "my cart"}:
        return {"action": "get_cart"}

    add_match = re.match(
        r"^add(?:\s+(?P<quantity>\d+))?\s+(?P<name>.+)$",
        text,
        flags=re.IGNORECASE,
    )
    if add_match:
        quantity = int(add_match.group("quantity") or "1")
        if quantity <= 0:
            return None
        return {
            "action": "add",
            "product_name": add_match.group("name").strip(),
            "quantity": quantity,
        }

    remove_match = re.match(
        r"^remove\s+(?P<name>.+)$",
        text,
        flags=re.IGNORECASE,
    )
    if remove_match:
        return {
            "action": "remove",
            "product_name": remove_match.group("name").strip(),
        }

    update_match = re.match(
        r"^update\s+(?P<name>.+?)\s+quantity\s+to\s+(?P<quantity>\d+)$",
        text,
        flags=re.IGNORECASE,
    )
    if update_match:
        quantity = int(update_match.group("quantity"))
        if quantity <= 0:
            return None
        return {
            "action": "update",
            "product_name": update_match.group("name").strip(),
            "quantity": quantity,
        }

    return {
        "action": "add",
        "product_name": text,
        "quantity": 1,
    }
