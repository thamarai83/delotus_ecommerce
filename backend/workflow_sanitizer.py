from copy import deepcopy
from typing import Any


SENSITIVE_KEYS = (
    "secret",
    "token",
    "password",
    "payment",
    "card",
)


def sanitize_workflow_data(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: sanitize_workflow_data(item)
            for key, item in deepcopy(value).items()
            if not any(word in key.lower() for word in SENSITIVE_KEYS)
        }
    if isinstance(value, list):
        return [sanitize_workflow_data(item) for item in value[:50]]
    return value
