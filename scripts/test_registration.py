
from app.domain.user_service import register_user
from app.db.connection import get_connection


email = "test.twiggy@example.com"

try:
    user_id = register_user(
        email=email,
        password="StrongPassword123",
        full_name="Test User",
        city="Bengaluru",
        diet="veg",
        allergens=["peanut", "dairy"],
        address="Test Address",
        default_budget=500,
    )

    print("Registration successful!")
    print("User ID:", user_id)

except ValueError as error:
    print("Registration error:", error)


# Verify the saved database record
connection = get_connection()

try:
    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,),
    ).fetchone()

    if user:
        print("\nDatabase verification:")
        print("Email:", user["email"])
        print("Name:", user["full_name"])
        print("City:", user["city"])
        print("Diet:", user["diet"])
        print("Allergens:", user["allergens_json"])
        print("Password stored as hash:", user["password_hash"] != "StrongPassword123")

finally:
    connection.close()
