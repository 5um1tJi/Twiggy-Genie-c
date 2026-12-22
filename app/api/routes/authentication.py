
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.domain.user_service import register_user, login_user


router = APIRouter()


# --------------------------------------------------
# Request schemas
# --------------------------------------------------

class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8)
    full_name: str
    city: str
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)

    address: str | None = None
    lat: float | None = None
    lng: float | None = None
    default_budget: int | None = Field(default=None, ge=0)


class LoginRequest(BaseModel):
    email: str
    password: str


# --------------------------------------------------
# Registration endpoint
# --------------------------------------------------

@router.post("/register")
def register(request: RegisterRequest):

    try:
        user_id = register_user(
            email=request.email,
            password=request.password,
            full_name=request.full_name,
            city=request.city,
            diet=request.diet,
            allergens=request.allergens,
            address=request.address,
            lat=request.lat,
            lng=request.lng,
            default_budget=request.default_budget,
        )

        return {
            "message": "Registration successful.",
            "user_id": user_id,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# --------------------------------------------------
# Login endpoint
# --------------------------------------------------

@router.post("/login")
def login(request: LoginRequest):

    try:
        token = login_user(
            email=request.email,
            password=request.password,
        )

        return {
            "access_token": token,
            "token_type": "bearer",
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )
