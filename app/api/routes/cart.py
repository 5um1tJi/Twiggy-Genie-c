
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.domain.cart_service import add_to_cart, view_cart
from app.core.auth import get_current_user
from app.domain.cart_service import add_to_cart


router = APIRouter()


class AddToCartRequest(BaseModel):
    menu_item_id: str
    quantity: int = Field(default=1, gt=0)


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
