
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.connection import get_connection


connection = get_connection()

try:
    print("USER LOCATION:")
    users = connection.execute("""
        SELECT city, lat, lng
        FROM users
        LIMIT 5
    """).fetchall()

    for user in users:
        print(dict(user))

    print("\nRESTAURANT LOCATIONS:")
    restaurants = connection.execute("""
        SELECT id, name, city, lat, lng
        FROM restaurants
        LIMIT 10
    """).fetchall()

    for restaurant in restaurants:
        print(dict(restaurant))

    print("\nMENU PREPARATION TIMES:")
    items = connection.execute("""
        SELECT id, name, prep_mins
        FROM menu_items
        LIMIT 10
    """).fetchall()

    for item in items:
        print(dict(item))

finally:
    connection.close()

from app.domain.user_service import create_evaluation_user
from app.core.security import verify_access_token
from app.db.connection import get_connection

token = create_evaluation_user(
    diet="veg",
    allergens=[],
    city="Bengaluru",
    budget=500,
)

user_id = verify_access_token(token)

connection = get_connection()

try:
    user = connection.execute(
        "SELECT city, lat, lng FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()

    print(dict(user))

finally:
    connection.close()