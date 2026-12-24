
from app.db.connection import get_connection


def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = None,
    open_only: bool = False,
):
    """
    Search restaurants using optional filters.
    """

    query = """
        SELECT
            id,
            name,
            city,
            cuisine,
            rating,
            is_open,
            open_hours,
            price_band,
            description
        FROM restaurants
        WHERE 1 = 1
    """

    parameters = []

    # City filter
    if city:
        query += " AND LOWER(city) = LOWER(?)"
        parameters.append(city.strip())

    # Cuisine filter
    if cuisine:
        query += " AND LOWER(cuisine) LIKE LOWER(?)"
        parameters.append(f"%{cuisine.strip()}%")

    # Minimum rating filter
    if min_rating is not None:
        query += " AND rating >= ?"
        parameters.append(min_rating)

    # Open restaurants only
    if open_only:
        query += " AND is_open = 1"

    query += " ORDER BY rating DESC, name ASC"

    connection = get_connection()

    try:
        rows = connection.execute(
            query,
            parameters,
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_restaurant_menu(restaurant_id: str):
    """
    Return all available menu items for a restaurant.
    """

    connection = get_connection()

    try:
        restaurant = connection.execute(
            """
            SELECT id, name, city, is_open, description
            FROM restaurants
            WHERE id = ?
            """,
            (restaurant_id,),
        ).fetchone()

        if restaurant is None:
            return None

        menu_items = connection.execute(
            """
            SELECT
                id,
                restaurant_id,
                name,
                price_inr,
                diet_tag,
                is_jain,
                allergens_json,
                spice_level,
                prep_mins,
                is_available
            FROM menu_items
            WHERE restaurant_id = ?
              AND is_available = 1
            ORDER BY name
            """,
            (restaurant_id,),
        ).fetchall()

        return {
            "restaurant": dict(restaurant),
            "menu_items": [dict(item) for item in menu_items],
        }

    finally:
        connection.close()
