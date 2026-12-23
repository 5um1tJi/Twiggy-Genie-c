
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.domain.cart_service import add_to_cart,view_cart,preview_order,place_order
from app.core.auth import get_current_user
from app.domain.cart_service import add_to_cart
from pydantic import BaseModel, Field

router = APIRouter()


class AddToCartRequest(BaseModel):
    menu_item_id: str
    quantity: int = Field(default=1, gt=0)

class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    high_value_confirmed: bool = False

@router.post("/items")
def add_item(
    request: AddToCartRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        result = add_to_cart(
            user_id=current_user["id"],
            menu_item_id=request.menu_item_id,
            quantity=request.quantity,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

@router.get("")
def get_cart(
    current_user: dict = Depends(get_current_user),
):
    return view_cart(current_user["id"])

@router.post("/preview")
def preview_user_order(
    current_user: dict = Depends(get_current_user),
):
    try:
        return preview_order(current_user["id"])

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.post("/place-order")
def place_user_order(
    request: PlaceOrderRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        return place_order(
            user_id=current_user["id"],
            confirmation_id=request.confirmation_id,
            high_value_confirmed=request.high_value_confirmed,
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))