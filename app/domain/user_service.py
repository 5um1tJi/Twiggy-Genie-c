
import json
import re
import uuid
from app.core.security import verify_password, create_access_token
from app.core.security import hash_password
from app.db.connection import get_connection
import secrets

ALLOWED_DIETS = {
    "veg",
    "jain",
    "eggetarian",
    "nonveg",
}


def register_user(
    email: str,
    password: str,
    full_name: str,
    city: str,
    diet: str,
    allergens: list[str],
    address: str | None = None,
    lat: float | None = None,
    lng: float | None = None,
    default_budget: int | None = None,
) -> str:
    """
    Register a new user.

    Returns:
        The newly created user's ID.

    Raises:
        ValueError: If input is invalid or email already exists.
    """

    # 1. Normalize and validate email
    email = email.strip().lower()

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, email):
        raise ValueError("Invalid email address.")

    # 2. Validate required fields
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    if not full_name.strip():
        raise ValueError("Full name is required.")

    if not city.strip():
        raise ValueError("City is required.")

    # 3. Validate diet
    if diet not in ALLOWED_DIETS:
        raise ValueError("Invalid diet preference.")

    # 4. Validate allergens
    if not isinstance(allergens, list):
        raise ValueError("Allergens must be a list.")

    # 5. Validate budget
    if default_budget is not None and default_budget < 0:
        raise ValueError("Budget cannot be negative.")

    # 6. Generate user ID and hash password
    user_id = str(uuid.uuid4())
    password_hash = hash_password(password)

    # 7. Save user in database
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (
                id,
                email,
                password_hash,
                full_name,
                city,
                address,
                lat,
                lng,
                diet,
                allergens_json,
                default_budget
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                email,
                password_hash,
                full_name.strip(),
                city.strip(),
                address,
                lat,
                lng,
                diet,
                json.dumps(allergens),
                default_budget,
            ),
        )

        connection.commit()

    except Exception as error:
        connection.rollback()

        # Convert duplicate email errors into a clear message.
        if "UNIQUE constraint failed: users.email" in str(error):
            raise ValueError("An account with this email already exists.")

        raise

    finally:
        connection.close()

    return user_id

def login_user(email: str, password: str) -> str:
    """
    Authenticate a user and return an access token.

    Raises:
        ValueError: If credentials are invalid.
    """

    email = email.strip().lower()

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

    finally:
        connection.close()

    # Use the same message for unknown email and wrong password.
    if user is None:
        raise ValueError("Invalid email or password.")

    if not verify_password(password, user["password_hash"]):
        raise ValueError("Invalid email or password.")

    return create_access_token(user["id"])

def create_evaluation_user(
    diet: str,
    allergens: list[str],
    city: str,
    budget: int,
) -> str:
    """
    Create a fresh isolated user for hackathon evaluation.

    Returns:
        A signed access token for the newly created user.
    """

    if diet not in ALLOWED_DIETS:
        raise ValueError("Invalid diet preference.")

    if not isinstance(allergens, list):
        raise ValueError("Allergens must be a list.")

    if not city or not city.strip():
        raise ValueError("City is required.")

    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise ValueError("Budget must be a non-negative integer.")
        # Estimate the delivery location using the city's restaurant coordinates.
    connection = get_connection()

    try:
        location = connection.execute(
            """
            SELECT AVG(lat) AS lat, AVG(lng) AS lng
            FROM restaurants
            WHERE LOWER(city) = LOWER(?)
              AND lat IS NOT NULL
              AND lng IS NOT NULL
            """,
            (city.strip(),),
        ).fetchone()

    finally:
        connection.close()

    if location is None or location["lat"] is None or location["lng"] is None:
        raise ValueError("Delivery location data is unavailable for this city.")

    user_lat = location["lat"]
    user_lng = location["lng"]
    user_id = str(uuid.uuid4())

    # Evaluation users receive internal, unusable login credentials.
    email = f"eval-{user_id}@twiggy.local"
    password_hash = hash_password(secrets.token_urlsafe(32))

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (
                id,
                email,
                password_hash,
                full_name,
                city,
                lat,
                lng,
                diet,
                allergens_json,
                default_budget
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                email,
                password_hash,
                "Evaluation User",
                city.strip(),
                user_lat,
                user_lng,
                diet,
                json.dumps(allergens),
                budget,
            ),
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return create_access_token(user_id)