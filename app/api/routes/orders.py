from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import get_current_user
from app.domain.order_service import get_order, advance_order_status, cancel_order


router = APIRouter()


# --------------------------------------------------
# Get order details
# --------------------------------------------------

@router.get("/{order_id}")
def track_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
):
    order = get_order(
        user_id=current_user["id"],
        order_id=order_id,
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found.",
        )

    return order

@router.post("/{order_id}/advance")
def advance_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
):
    try:
        return advance_order_status(
            user_id=current_user["id"],
            order_id=order_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

@router.post("/{order_id}/cancel")
def cancel_user_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
):
    try:
        return cancel_order(
            user_id=current_user["id"],
            order_id=order_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )