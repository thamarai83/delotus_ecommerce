
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from backend.cart import sync_cart_excel
from backend.order_service import checkout, get_orders
from backend.security import verify_api_key
from backend.security import (
    require_customer_session,
    validate_session_owner
)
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


@router.post("/checkout", status_code=201)
def place_order(request: CheckoutRequest):

    try:
        result = checkout(request.session_id)

        sync_cart_excel(request.session_id)

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
@router.get("/history/{session_id}")
def order_history(
    session_id: str,
    verified_session: str = Depends(require_customer_session)
):
    validate_session_owner(session_id, verified_session)

    return get_orders(session_id)