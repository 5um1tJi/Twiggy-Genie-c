import math
import json
import uuid
import hashlib
from app.db.connection import get_connection
from datetime import datetime, timezone
# --------------------------------------------------
# Dietary compatibility
# --------------------------------------------------
def calculate_order_eta(connection, user_id: str, restaurant_id: str, cart_id: str):
    """
    Estimate delivery ETA using preparation time and distance.

    Road distance = straight-line distance * 1.3
    Assumed delivery speed = 20 km/hour.
    """

    locations = connection.execute(
        """
        SELECT
            u.lat AS user_lat,
            u.lng AS user_lng,
            r.lat AS restaurant_lat,
            r.lng AS restaurant_lng
        FROM users u
        JOIN restaurants r ON r.id = ?
        WHERE u.id = ?
        """,
        (restaurant_id, user_id),
    ).fetchone()

    if locations is None:
        raise ValueError("User or restaurant not found.")

    # Coordinates are required for distance-based travel time.
    if any(
        locations[key] is None
        for key in ("user_lat", "user_lng", "restaurant_lat", "restaurant_lng")
    ):
        return None

    preparation = connection.execute(
        """
        SELECT MAX(mi.prep_mins) AS preparation_mins
        FROM cart_items ci
        JOIN menu_items mi ON mi.id = ci.menu_item_id
        WHERE ci.cart_id = ?
        """,
        (cart_id,),
    ).fetchone()

    preparation_mins = preparation["preparation_mins"] or 0

    # Haversine formula: calculate straight-line distance in kilometres.
    lat1 = math.radians(locations["user_lat"])
    lon1 = math.radians(locations["user_lng"])
    lat2 = math.radians(locations["restaurant_lat"])
    lon2 = math.radians(locations["restaurant_lng"])

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    distance_km = 6371 * 2 * math.asin(math.sqrt(a))

    # Approximate road distance and delivery travel time.
    road_distance_km = distance_km * 1.3
    travel_mins = math.ceil((road_distance_km / 20) * 60)

    return preparation_mins + travel_mins
def is_diet_compatible(
    user_diet: str,
    dish_diet: str,
    is_jain: bool,
) -> bool:
    """
    Check whether a dish is compatible with the user's diet.
    """

    if user_diet == "jain":
        return dish_diet == "veg" and is_jain

    if user_diet == "veg":
        return dish_diet == "veg"

    if user_diet == "eggetarian":
        return dish_diet in {"veg", "egg"}

    if user_diet == "nonveg":
        return dish_diet in {"veg", "egg", "nonveg"}

    return False


# --------------------------------------------------
# Add item to cart
# --------------------------------------------------

def add_to_cart(
    user_id: str,
    menu_item_id: str,
    quantity: int = 1,
):
    """
    Add a menu item to the authenticated user's cart.

    Enforces:
    - Restaurant availability
    - Menu item availability
    - Dietary compatibility
    - Allergen restrictions
    - One restaurant per cart
    """

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")

    connection = get_connection()

    try:
        # Begin a transaction so cart changes happen together.
        connection.execute("BEGIN IMMEDIATE")

        # 1. Fetch user profile.
        user = connection.execute(
            """
            SELECT id, diet, allergens_json
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

        if user is None:
            raise ValueError("User not found.")

        user_allergens = {
            allergen.strip().lower()
            for allergen in json.loads(user["allergens_json"])
        }

        # 2. Fetch menu item and its restaurant.
        item = connection.execute(
            """
            SELECT
                m.id,
                m.restaurant_id,
                m.name,
                m.price_inr,
                m.diet_tag,
                m.is_jain,
                m.allergens_json,
                m.is_available,
                r.name AS restaurant_name,
                r.is_open
            FROM menu_items AS m
            JOIN restaurants AS r
                ON r.id = m.restaurant_id
            WHERE m.id = ?
            """,
            (menu_item_id,),
        ).fetchone()

        if item is None:
            raise ValueError("Menu item not found.")

        # 3. Check restaurant status.
        if not item["is_open"]:
            raise ValueError("This restaurant is currently closed.")

        # 4. Check menu item availability.
        if not item["is_available"]:
            raise ValueError("This menu item is unavailable.")

        # 5. Check dietary compatibility.
        if not is_diet_compatible(
            user["diet"],
            item["diet_tag"],
            bool(item["is_jain"]),
        ):
            raise ValueError("This dish does not match your dietary preference.")

        # 6. Check allergen restrictions.
        dish_allergens = {
            allergen.strip().lower()
            for allergen in json.loads(item["allergens_json"])
        }

        conflicting_allergens = user_allergens & dish_allergens

        if conflicting_allergens:
            raise ValueError(
                "Dish contains your restricted allergen(s): "
                + ", ".join(sorted(conflicting_allergens))
            )

        # 7. Fetch or create the user's cart.
        cart = connection.execute(
            """
            SELECT id, restaurant_id
            FROM carts
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if cart is None:
            cart_id = str(uuid.uuid4())

            connection.execute(
                """
                INSERT INTO carts (id, user_id, restaurant_id)
                VALUES (?, ?, ?)
                """,
                (cart_id, user_id, item["restaurant_id"]),
            )

        else:
            cart_id = cart["id"]

            # A cart cannot contain items from different restaurants.
            if cart["restaurant_id"] != item["restaurant_id"]:
                raise ValueError(
                    "Your cart already contains items from another restaurant. "
                    "Clear your cart before ordering from a different restaurant."
                )

        # 8. Add item or increase its quantity.
        existing_item = connection.execute(
            """
            SELECT id
            FROM cart_items
            WHERE cart_id = ? AND menu_item_id = ?
            """,
            (cart_id, menu_item_id),
        ).fetchone()

        if existing_item:
            connection.execute(
                """
                UPDATE cart_items
                SET quantity = quantity + ?
                WHERE id = ?
                """,
                (quantity, existing_item["id"]),
            )

        else:
            connection.execute(
                """
                INSERT INTO cart_items (
                    id,
                    cart_id,
                    menu_item_id,
                    quantity,
                    unit_price_inr
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    cart_id,
                    menu_item_id,
                    quantity,
                    item["price_inr"],
                ),
            )

        # 9. Update cart timestamp.
        connection.execute(
            """
            UPDATE carts
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (cart_id,),
        )

        connection.commit()

        # Calculate current cart total.
        total = connection.execute(
            """
            SELECT COALESCE(SUM(quantity * unit_price_inr), 0)
            FROM cart_items
            WHERE cart_id = ?
            """,
            (cart_id,),
        ).fetchone()[0]

        return {
            "message": "Item added to cart.",
            "cart_id": cart_id,
            "restaurant": item["restaurant_name"],
            "item": item["name"],
            "quantity_added": quantity,
            "cart_total_inr": total,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def view_cart(user_id: str):
    """
    Retrieve the authenticated user's cart.
    """

    connection = get_connection()

    try:
        cart = connection.execute(
            """
            SELECT
                c.id AS cart_id,
                c.restaurant_id,
                r.name AS restaurant_name
            FROM carts AS c
            LEFT JOIN restaurants AS r
                ON r.id = c.restaurant_id
            WHERE c.user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if cart is None:
            return {
                "cart_id": None,
                "restaurant": None,
                "items": [],
                "total_inr": 0,
            }

        items = connection.execute(
            """
            SELECT
                ci.menu_item_id,
                mi.name,
                ci.quantity,
                ci.unit_price_inr,
                ci.quantity * ci.unit_price_inr AS subtotal_inr
            FROM cart_items AS ci
            JOIN menu_items AS mi
                ON mi.id = ci.menu_item_id
            WHERE ci.cart_id = ?
            ORDER BY mi.name
            """,
            (cart["cart_id"],),
        ).fetchall()

        total = sum(item["subtotal_inr"] for item in items)

        return {
            "cart_id": cart["cart_id"],
            "restaurant": cart["restaurant_name"],
            "items": [dict(item) for item in items],
            "total_inr": total,
        }

    finally:
        connection.close()

def generate_cart_hash(user_id: str) -> str:
    """
    Generate a SHA-256 hash representing the current cart state.

    The hash changes whenever the cart's items, quantities,
    or stored prices change.
    """

    connection = get_connection()

    try:
        cart = connection.execute(
            """
            SELECT id, restaurant_id
            FROM carts
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if cart is None:
            raise ValueError("Your cart is empty.")

        items = connection.execute(
            """
            SELECT
                menu_item_id,
                quantity,
                unit_price_inr
            FROM cart_items
            WHERE cart_id = ?
            ORDER BY menu_item_id
            """,
            (cart["id"],),
        ).fetchall()

        if not items:
            raise ValueError("Your cart is empty.")

        cart_data = {
            "cart_id": cart["id"],
            "restaurant_id": cart["restaurant_id"],
            "items": [dict(item) for item in items],
        }

        cart_json = json.dumps(
            cart_data,
            sort_keys=True,
            separators=(",", ":"),
        )

        return hashlib.sha256(cart_json.encode("utf-8")).hexdigest()

    finally:
        connection.close()
from datetime import datetime, timedelta, timezone


def preview_order(user_id: str):
    """
    Generate a temporary confirmation for the user's current cart.
    Confirmation expires after 5 minutes.
    """

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # 1. Fetch the user's cart.
        cart = connection.execute(
            """
            SELECT c.id, c.restaurant_id, r.name AS restaurant_name, r.is_open
            FROM carts c
            JOIN restaurants r ON r.id = c.restaurant_id
            WHERE c.user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if cart is None:
            raise ValueError("Your cart is empty.")

        if not cart["is_open"]:
            raise ValueError("This restaurant is currently closed.")

        # 2. Fetch cart items and calculate total.
        items = connection.execute(
            """
            SELECT menu_item_id, quantity, unit_price_inr
            FROM cart_items
            WHERE cart_id = ?
            ORDER BY menu_item_id
            """,
            (cart["id"],),
        ).fetchall()

        if not items:
            raise ValueError("Your cart is empty.")

        total = sum(
            item["quantity"] * item["unit_price_inr"]
            for item in items
        )

        # 3. Generate cart hash.
        cart_data = {
            "cart_id": cart["id"],
            "restaurant_id": cart["restaurant_id"],
            "items": [dict(item) for item in items],
        }

        cart_json = json.dumps(
            cart_data,
            sort_keys=True,
            separators=(",", ":"),
        )

        cart_hash = hashlib.sha256(
            cart_json.encode("utf-8")
        ).hexdigest()

        # 4. Generate confirmation ID and expiry.
        confirmation_id = str(uuid.uuid4())

        expires_at = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat()

        # 5. Store confirmation.
        connection.execute(
            """
            INSERT INTO order_confirmations (
                confirmation_id,
                user_id,
                cart_hash,
                total_inr,
                high_value_confirmed,
                expires_at
            )
            VALUES (?, ?, ?, ?, 0, ?)
            """,
            (
                confirmation_id,
                user_id,
                cart_hash,
                total,
                expires_at,
            ),
        )

        connection.commit()

        return {
            "message": "Order preview generated successfully.",
            "confirmation_id": confirmation_id,
            "restaurant": cart["restaurant_name"],
            "items": [
                {
                    "menu_item_id": item["menu_item_id"],
                    "quantity": item["quantity"],
                    "unit_price_inr": item["unit_price_inr"],
                    "subtotal_inr": (
                        item["quantity"] * item["unit_price_inr"]
                    ),
                }
                for item in items
            ],
            "total_inr": total,
            "requires_high_value_confirmation": total > 2000,
            "expires_at": expires_at,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def place_order(
    user_id: str,
    confirmation_id: str,
    high_value_confirmed: bool = False,
):
    """
    Place an order using a valid order confirmation.

    Enforces:
    - Confirmation ownership
    - Confirmation expiry
    - Single-use confirmation
    - Cart integrity
    - High-value order approval
    - Restaurant availability
    """

    if not isinstance(high_value_confirmed, bool):
        raise ValueError("High-value confirmation must be a boolean.")

    connection = get_connection()

    try:
        # Lock the database transaction to prevent concurrent reuse.
        connection.execute("BEGIN IMMEDIATE")

        # 1. Retrieve confirmation belonging to this user.
        confirmation = connection.execute(
            """
            SELECT *
            FROM order_confirmations
            WHERE confirmation_id = ?
              AND user_id = ?
            """,
            (confirmation_id, user_id),
        ).fetchone()

        if confirmation is None:
            raise ValueError("Invalid order confirmation.")

        # 2. Check whether confirmation was already used.
        if confirmation["used_at"] is not None:
            raise ValueError("This order confirmation has already been used.")

        # 3. Check expiry.
        expiry = datetime.fromisoformat(confirmation["expires_at"])

        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if datetime.now(timezone.utc) >= expiry:
            raise ValueError("Order confirmation has expired. Preview your order again.")

        # 4. Retrieve current cart and restaurant.
        cart = connection.execute(
            """
            SELECT
                c.id,
                c.restaurant_id,
                r.name AS restaurant_name,
                r.is_open
            FROM carts c
            JOIN restaurants r
                ON r.id = c.restaurant_id
            WHERE c.user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if cart is None:
            raise ValueError("Your cart is empty.")

        if not cart["is_open"]:
            raise ValueError("This restaurant is currently closed.")

        # 5. Retrieve current cart items.
        items = connection.execute(
            """
            SELECT
                ci.menu_item_id,
                mi.name,
                ci.quantity,
                ci.unit_price_inr
            FROM cart_items ci
            JOIN menu_items mi
                ON mi.id = ci.menu_item_id
            WHERE ci.cart_id = ?
            ORDER BY ci.menu_item_id
            """,
            (cart["id"],),
        ).fetchall()

        if not items:
            raise ValueError("Your cart is empty.")

        # 6. Recalculate cart total.
        total = sum(
            item["quantity"] * item["unit_price_inr"]
            for item in items
        )

        # 7. Recalculate cart hash.
        cart_data = {
            "cart_id": cart["id"],
            "restaurant_id": cart["restaurant_id"],
            "items": [
                {
                    "menu_item_id": item["menu_item_id"],
                    "quantity": item["quantity"],
                    "unit_price_inr": item["unit_price_inr"],
                }
                for item in items
            ],
        }

        cart_json = json.dumps(
            cart_data,
            sort_keys=True,
            separators=(",", ":"),
        )

        current_hash = hashlib.sha256(
            cart_json.encode("utf-8")
        ).hexdigest()

        # 8. Verify that cart has not changed since preview.
        if current_hash != confirmation["cart_hash"]:
            raise ValueError(
                "Your cart has changed since preview. Please preview again."
            )

        # 9. Verify stored total.
        if total != confirmation["total_inr"]:
            raise ValueError(
                "Order total has changed. Please preview again."
            )

        # 10. Require explicit approval above ₹2,000.
        if total > 2000 and not high_value_confirmed:
            raise ValueError(
                "This order exceeds ₹2,000. Explicit confirmation is required."
            )

        # 11. Create the order.
        order_id = str(uuid.uuid4())
                # Calculate estimated delivery time.
        eta_mins = calculate_order_eta(
            connection=connection,
            user_id=user_id,
            restaurant_id=cart["restaurant_id"],
            cart_id=cart["id"],
        )

        connection.execute(
            """
            INSERT INTO orders (
                id,
                user_id,
                restaurant_id,
                status,
                total_inr,
                eta_mins
            )
            VALUES (?, ?, ?, 'PLACED', ?, ?)
            """,
            (
                order_id,
                user_id,
                cart["restaurant_id"],
                total,
                eta_mins,
            ),
        )

        # 12. Store permanent snapshots of ordered items.
        for item in items:
            connection.execute(
                """
                INSERT INTO order_items (
                    id,
                    order_id,
                    menu_item_id,
                    name_snapshot,
                    quantity,
                    unit_price_inr
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    order_id,
                    item["menu_item_id"],
                    item["name"],
                    item["quantity"],
                    item["unit_price_inr"],
                ),
            )

        # 13. Mark confirmation as used.
        cursor = connection.execute(
            """
            UPDATE order_confirmations
            SET used_at = ?,
                high_value_confirmed = ?
            WHERE confirmation_id = ?
              AND user_id = ?
              AND used_at IS NULL
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                int(total > 2000 and high_value_confirmed),
                confirmation_id,
                user_id,
            ),
        )

        if cursor.rowcount != 1:
            raise ValueError(
                "Order confirmation has already been used or is invalid."
            )
        #-----------------------
        # 14. Empty the cart after successful placement.
        connection.execute(
            """
            DELETE FROM cart_items
            WHERE cart_id = ?
            """,
            (cart["id"],),
        )

        connection.commit()

        return {
            "message": "Order placed successfully.",
            "order_id": order_id,
            "restaurant": cart["restaurant_name"],
            "status": "PLACED",
            "total_inr": total,
            "items": [
                {
                    "name": item["name"],
                    "quantity": item["quantity"],
                    "unit_price_inr": item["unit_price_inr"],
                }
                for item in items
            ],
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()