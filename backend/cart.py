from fastapi import APIRouter, HTTPException, Depends, Header
from uuid import uuid4
from backend.security import verify_api_key
from pydantic import BaseModel, Field
from backend.cart_service import add_to_cart, get_cart
from backend.cart_service import add_to_cart
import logging
from backend.excel_service import export_cart_to_excel
from backend.security import (
    require_customer_session,
    validate_session_owner
)

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/api/cart",
    tags=["Shopping Cart"],
    dependencies=[Depends(verify_api_key)]
)
def sync_cart_excel(session_id: str):
    try:
        export_cart_to_excel(session_id)
    except Exception:
        logger.exception("Excel synchronization failed")

class AddToCartRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)


@router.post("/add")
def add_product(
    request: AddToCartRequest,
    verified_session: str = Depends(require_customer_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    validate_session_owner(request.session_id, verified_session)

    try:
        result = add_to_cart(
            session_id=request.session_id,
            product_id=request.product_id,
            quantity=request.quantity,
            idempotency_key=idempotency_key or uuid4().hex,
        )

        # Synchronize Excel after database commit
        sync_cart_excel(request.session_id)

        return result

    except ValueError as error:
        if str(error) == "Product not found":
            status_code = 404
        elif str(error) == "Insufficient stock":
            status_code = 409
        elif str(error) == "Idempotency key conflict":
            status_code = 409
        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )
@router.get("/{session_id}")
def view_cart(
    session_id: str,
    verified_session: str = Depends(require_customer_session),
):
    validate_session_owner(session_id, verified_session)
    return get_cart(session_id)

from backend.cart_service import (
    add_to_cart,
    get_cart,
    update_cart_quantity,
    remove_from_cart
)
class UpdateCartRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


@router.put("/update")
def update_quantity(
    request: UpdateCartRequest,
    verified_session: str = Depends(require_customer_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    validate_session_owner(request.session_id, verified_session)
    try:
        result = update_cart_quantity(
            session_id=request.session_id,
            product_id=request.product_id,
            quantity=request.quantity,
            idempotency_key=idempotency_key or uuid4().hex,
        )

        # Update Excel after database commit
        sync_cart_excel(request.session_id)

        return result

    except ValueError as error:
        if str(error) == "Insufficient stock":
            status_code = 409
        elif str(error) in (
            "Product not found",
            "Cart not found",
            "Cart item not found"
        ):
            status_code = 404
        elif str(error) == "Idempotency key conflict":
            status_code = 409
        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )
@router.delete("/{session_id}/{product_id}")
def remove_product(
    session_id: str,
    product_id: int,
    verified_session: str = Depends(require_customer_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    validate_session_owner(session_id, verified_session)

    try:
        result = remove_from_cart(
            session_id=session_id,
            product_id=product_id,
            idempotency_key=idempotency_key or uuid4().hex,
        )

        # Synchronize Excel after database commit
        sync_cart_excel(session_id)

        return result

    except ValueError as error:
        if str(error) == "Idempotency key conflict":
            raise HTTPException(
                status_code=409,
                detail=str(error)
            )
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )