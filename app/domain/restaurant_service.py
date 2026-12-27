
from app.db.connection import get_connection
import json

def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = None,
    open_only: bool = False,
    dish_name: str | None = None,
):
    """
    Search restaurants using optional city, cuisine,
    rating, availability and dish-name filters.
    """

    query = """
        SELECT
            r.id,
            r.name,
            r.city,
            r.cuisine,
            r.rating,
            r.is_open,
            r.open_hours,
            r.price_band,
            r.description
        FROM restaurants r
        WHERE 1 = 1
    """

    parameters = []

    if city:
        query += " AND LOWER(r.city) = LOWER(?)"
        parameters.append(city.strip())

    if cuisine:
        query += " AND LOWER(r.cuisine) LIKE LOWER(?)"
        parameters.append(f"%{cuisine.strip()}%")

    if min_rating is not None:
        query += " AND r.rating >= ?"
        parameters.append(min_rating)

    if open_only:
        query += " AND r.is_open = 1"

    if dish_name:
        query += """
            AND EXISTS (
                SELECT 1
                FROM menu_items m
                WHERE m.restaurant_id = r.id
                AND m.is_available = 1
                AND LOWER(m.name) LIKE LOWER(?)
            )
        """
        parameters.append(f"%{dish_name.strip()}%")

    query += " ORDER BY r.rating DESC, r.name ASC"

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
def filter_menu_for_user(menu_items, user_diet, user_allergens):
    """
    Return only menu items compatible with the user's diet
    and with known allergen information that has no overlap
    with the user's listed allergies.
    """

    allowed_diets = {
        "jain": {"veg", "jain"},
        "veg": {"veg", "jain"},
        "eggetarian": {"veg", "jain", "eggetarian"},
        "nonveg": {"veg", "jain", "eggetarian", "nonveg"},
    }

    user_diet = (user_diet or "").strip().lower()

    if user_diet not in allowed_diets:
        raise ValueError("Unknown user dietary preference.")

    user_allergens = {
        str(allergen).strip().lower()
        for allergen in user_allergens
    }

    safe_items = []

    for item in menu_items:
        item = dict(item)

        item_diet = str(item.get("diet_tag") or "").strip().lower()

        # Check dietary compatibility.
        if item_diet not in allowed_diets[user_diet]:
            continue

        # Jain users must only receive Jain-compatible dishes.
        if user_diet == "jain" and not item.get("is_jain"):
            continue

        # Missing or invalid allergen information is unknown.
        raw_allergens = item.get("allergens_json")

        if raw_allergens is None or raw_allergens == "":
            continue

        try:
            item_allergens = (
                json.loads(raw_allergens)
                if isinstance(raw_allergens, str)
                else raw_allergens
            )
        except (json.JSONDecodeError, TypeError):
            continue

        if not isinstance(item_allergens, list):
            continue

        item_allergens = {
            str(allergen).strip().lower()
            for allergen in item_allergens
        }

        # Exclude dishes containing any listed user allergen.
        if user_allergens.intersection(item_allergens):
            continue

        safe_items.append(item)

    return safe_items