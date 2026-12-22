
from fastapi import APIRouter, Query

from app.domain.restaurant_service import search_restaurants
from fastapi import HTTPException
from app.domain.restaurant_service import get_restaurant_menu

router = APIRouter()


@router.get("/restaurants")
def get_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=5),
    open_only: bool = False,
):
    restaurants = search_restaurants(
        city=city,
        cuisine=cuisine,
        min_rating=min_rating,
        open_only=open_only,
    )

    return {
        "count": len(restaurants),
        "restaurants": restaurants,
    }


@router.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str):

    result = get_restaurant_menu(restaurant_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found.",
        )

    return result
