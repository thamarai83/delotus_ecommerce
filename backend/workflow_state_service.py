from typing import Any

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import WorkflowSession
from backend.workflow_sanitizer import sanitize_workflow_data


def get_workflow_state(session_id: str) -> dict:
    with SessionLocal() as db:
        row = db.scalar(
            select(WorkflowSession).where(
                WorkflowSession.session_id == session_id
            )
        )
        if row is None:
            return {"messages": [], "workflow_state": {}}
        return {
            "messages": sanitize_workflow_data(row.messages or []),
            "workflow_state": sanitize_workflow_data(
                row.workflow_state or {}
            ),
        }


def save_workflow_state(
    session_id: str,
    workflow_state: dict,
    message: dict | None = None,
) -> dict:
    safe_state = sanitize_workflow_data(workflow_state)

    with SessionLocal.begin() as db:
        row = db.scalar(
            select(WorkflowSession).where(
                WorkflowSession.session_id == session_id
            )
        )
        if row is None:
            row = WorkflowSession(
                session_id=session_id,
                messages=[],
                workflow_state=safe_state,
            )
            db.add(row)
        else:
            row.workflow_state = safe_state

        if message:
            safe_message = sanitize_workflow_data(message)
            messages = list(row.messages or [])
            messages.append(safe_message)
            row.messages = messages[-50:]

    return get_workflow_state(session_id)
