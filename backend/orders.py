
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.cart import sync_cart_excel
from backend.order_service import (
    approve_checkout,
    checkout,
    get_orders,
    prepare_checkout,
)
from backend.security import verify_api_key
from backend.security import (
    require_customer_session,
    validate_session_owner
)
from backend.excel_service import export_orders_to_excel
router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
    dependencies=[Depends(verify_api_key)]
)

class CheckoutRequest(BaseModel):
    session_id: str = Field(
        min_length=1,
        max_length=100
    )
    approval_token: str = Field(min_length=1, max_length=128)


class PrepareCheckoutRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)


class ApproveCheckoutRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    approval_token: str = Field(min_length=1, max_length=128)


@router.post("/prepare")
def prepare_order(
    request: PrepareCheckoutRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)
    try:
        return prepare_checkout(request.session_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.post("/approve")
def approve_order(
    request: ApproveCheckoutRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)
    try:
        return approve_checkout(
            request.session_id,
            request.approval_token,
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.post("/checkout", status_code=201)
def place_order(
    request: CheckoutRequest,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(request.session_id, verified_session)

    try:
        result = checkout(
            request.session_id,
            request.approval_token,
        )

        sync_cart_excel(request.session_id)

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
@router.get("/export/{session_id}")
def export_orders(
    session_id: str,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(session_id, verified_session)
    try:
        path = export_orders_to_excel(session_id)
        return FileResponse(
            path,
            filename=f"de-lotus-orders-{session_id[:8]}.xlsx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Order export failed: {type(error).__name__}",
        )


@router.get("/history/{session_id}")
def order_history(
    session_id: str,
    verified_session: str = Depends(require_customer_session)
):
    validate_session_owner(session_id, verified_session)

    return get_orders(session_id)