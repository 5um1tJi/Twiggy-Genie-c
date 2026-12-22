
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.domain.user_service import create_evaluation_user
# from fastapi import Depends
# from app.core.auth import get_current_user

router = APIRouter()


class EvaluationTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]

    allergens: list[str] = Field(default_factory=list)

    city: str = Field(min_length=1)

    budget: int = Field(ge=0)


class EvaluationTokenResponse(BaseModel):
    token: str


@router.post(
    "/eval/token",
    response_model=EvaluationTokenResponse,
)
def generate_evaluation_token(
    request: EvaluationTokenRequest,
):
    try:
        token = create_evaluation_user(
            diet=request.diet,
            allergens=request.allergens,
            city=request.city,
            budget=request.budget,
        )

        return {"token": token}

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )
# @router.get("/me")
# def get_my_profile(
#     current_user: dict = Depends(get_current_user),
# ):
#     return {
#         "user": current_user
#     }