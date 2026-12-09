from uuid import uuid4

from database.connection import SessionLocal
from database.models import SupportTicket
from backend.gmail_transport import (
    draft_gmail_escalation,
    send_approved_gmail_escalation,
)


def create_support_ticket(session_id: str, customer_query: str):
    customer_query = customer_query.strip()
    if not customer_query:
        raise ValueError("Customer query is required")

    with SessionLocal.begin() as db:
        ticket = SupportTicket(
            ticket_number=f"SUP-{uuid4().hex.upper()[:12]}",
            session_id=session_id,
            customer_query=customer_query,
            status="OPEN",
            gmail_status="NOT_SENT",
        )
        db.add(ticket)
        db.flush()
        return {
            "ticket_number": ticket.ticket_number,
            "status": ticket.status,
            "gmail_status": ticket.gmail_status,
        }
