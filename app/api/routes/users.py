
import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.auth import get_current_user
from app.db.connection import get_connection
router = APIRouter()


class UpdateProfileRequest(BaseModel):
    full_name: str = Field(min_length=1)
    city: str = Field(min_length=1)

    address: str | None = None
    lat: float | None = None
    lng: float | None = None

    diet: Literal["veg", "jain", "eggetarian", "nonveg"]

    allergens: list[str] = Field(default_factory=list)

    default_budget: int | None = Field(default=None, ge=0)


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user),
):
    """
    Return the authenticated user's profile.
    """

    profile = current_user.copy()

    profile["allergens"] = json.loads(
        profile.pop("allergens_json")
    )

    return profile


@router.put("/me")
def update_my_profile(
    request: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
):
    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE users
            SET
                full_name = ?,
                city = ?,
                address = ?,
                lat = ?,
                lng = ?,
                diet = ?,
                allergens_json = ?,
                default_budget = ?
            WHERE id = ?
            """,
            (
                request.full_name.strip(),
                request.city.strip(),
                request.address,
                request.lat,
                request.lng,
                request.diet,
                json.dumps(request.allergens),
                request.default_budget,
                current_user["id"],
            ),
        )

        connection.commit()

    finally:
        connection.close()

    return {
        "message": "Profile updated successfully."
    }
