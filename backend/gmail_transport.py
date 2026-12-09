import os
from uuid import uuid4


def draft_gmail_escalation(
    ticket_number: str,
    customer_query: str,
    support_recipient: str | None = None,
) -> dict:
    return {
        "ticket_number": ticket_number,
        "recipient": support_recipient or os.getenv("SUPPORT_RECIPIENT"),
        "subject": f"De Lotus support escalation {ticket_number}",
        "body": (
            f"Support ticket: {ticket_number}\n"
            f"Customer-approved query:\n{customer_query}\n"
        ),
        "approval_required": True,
        "send_status": "DRAFT_ONLY",
    }


def send_approved_gmail_escalation(draft: dict, approved: bool) -> dict:
    if not approved:
        raise ValueError("Gmail escalation requires explicit approval")

    if os.getenv("GMAIL_TRANSPORT") == "mock":
        message_id = f"mock-{uuid4().hex}"
        return {
            "ticket_number": draft["ticket_number"],
            "gmail_status": "SUBMITTED",
            "provider_message_id": message_id,
            "delivery_claim": "not-confirmed",
        }

    return {
        "ticket_number": draft["ticket_number"],
        "gmail_status": "NOT_SENT",
        "provider_message_id": None,
        "delivery_claim": "not-confirmed",
        "reason": "Gmail transport is not configured",
    }
