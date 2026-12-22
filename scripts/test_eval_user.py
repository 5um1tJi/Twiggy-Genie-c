
from app.domain.user_service import create_evaluation_user
from app.core.security import verify_access_token
from app.db.connection import get_connection

token1 = create_evaluation_user(
    diet="veg",
    allergens=["peanut"],
    city="Bengaluru",
    budget=500,
)

token2 = create_evaluation_user(
    diet="jain",
    allergens=["dairy"],
    city="Mumbai",
    budget=700,
)

user_id1 = verify_access_token(token1)
user_id2 = verify_access_token(token2)

print("First evaluation user:", user_id1)
print("Second evaluation user:", user_id2)

print("Different users:", user_id1 != user_id2)

connection = get_connection()

try:
    users = connection.execute(
        """
        SELECT id, city, diet, allergens_json, default_budget
        FROM users
        WHERE id IN (?, ?)
        ORDER BY id
        """,
        (user_id1, user_id2),
    ).fetchall()

    print("\nSaved evaluation profiles:")

    for user in users:
        print(dict(user))

finally:
    connection.close()