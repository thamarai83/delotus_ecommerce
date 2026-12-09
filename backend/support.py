from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.security import (
    require_customer_session,
    validate_session_owner,
    verify_api_key,
)
from backend.support_service import (
    create_support_ticket,
    draft_gmail_escalation,
    send_approved_gmail_escalation,
)


router = APIRouter(
    prefix="/api/support",
    tags=["Support"],
    dependencies=[Depends(verify_api_key)],
)


class CreateTicketRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    customer_query: str = Field(min_length=1, max_length=5000)


class GmailDraftRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    ticket_number: str = Field(min_length=1, max_length=50)
    customer_query: str = Field(min_length=1, max_length=5000)
    recipient: str | None = None


class GmailSendRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    ticket_number: str = Field(min_length=1, max_length=50)
    customer_query: str = Field(min_length=1, max_length=5000)
    recipient: str | None = None
    approved: bool


@router.post("/tickets")
def create_ticket(
    request: CreateTicketRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)
    try:
        return create_support_ticket(
            request.session_id,
            request.customer_query,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.post("/gmail/draft")
def gmail_draft(
    request: GmailDraftRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)
    return draft_gmail_escalation(
        request.ticket_number,
        request.customer_query,
        request.recipient,
    )


@router.post("/gmail/send")
def gmail_send(
    request: GmailSendRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)
    draft = draft_gmail_escalation(
        request.ticket_number,
        request.customer_query,
        request.recipient,
    )
    try:
        return send_approved_gmail_escalation(
            draft,
            request.approved,
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
