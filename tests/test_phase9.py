import os

from backend.excel_safety import safe_excel_text
from backend.gmail_transport import (
    draft_gmail_escalation,
    send_approved_gmail_escalation,
)


def test_excel_formula_injection_is_prefixed():
    assert safe_excel_text("=SUM(1,1)") == "'=SUM(1,1)"
    assert safe_excel_text("Normal Product") == "Normal Product"


def test_gmail_requires_explicit_approval():
    draft = draft_gmail_escalation(
        "SUP-123",
        "Where is my refund?",
    )
    try:
        send_approved_gmail_escalation(draft, False)
    except ValueError as error:
        assert str(error) == "Gmail escalation requires explicit approval"
    else:
        raise AssertionError("Unapproved Gmail send was allowed")


def test_mock_gmail_does_not_claim_delivery():
    os.environ["GMAIL_TRANSPORT"] = "mock"
    draft = draft_gmail_escalation(
        "SUP-456",
        "Send help",
    )
    result = send_approved_gmail_escalation(draft, True)
    assert result["gmail_status"] == "SUBMITTED"
    assert result["delivery_claim"] == "not-confirmed"


def test_gmail_draft_does_not_invent_a_support_recipient(monkeypatch):
    monkeypatch.delenv("SUPPORT_RECIPIENT", raising=False)
    draft = draft_gmail_escalation("SUP-789", "Need help")
    assert draft["recipient"] is None
