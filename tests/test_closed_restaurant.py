import uuid

from app.db.connection import get_connection
from app.domain.user_service import create_evaluation_user
from app.domain.order_service import advance_order_status
from app.core.security import verify_access_token


def main():
    token = create_evaluation_user(
        diet="veg",
        allergens=[],
        city="Bengaluru",
        budget=500,
    )
    user_id = verify_access_token(token)

    order_id = str(uuid.uuid4())
    restaurant_id = "R002"

    connection = get_connection()

    try:
        restaurant = connection.execute(
            "SELECT is_open FROM restaurants WHERE id = ?",
            (restaurant_id,),
        ).fetchone()

        if restaurant is None or not restaurant["is_open"]:
            raise RuntimeError("Test restaurant must initially be open.")

        connection.execute(
            """
            INSERT INTO orders (
                id, user_id, restaurant_id, status, total_inr
            )
            VALUES (?, ?, ?, 'PLACED', 100)
            """,
            (order_id, user_id, restaurant_id),
        )

        connection.execute(
            "UPDATE restaurants SET is_open = 0 WHERE id = ?",
            (restaurant_id,),
        )
        connection.commit()

        try:
            advance_order_status(user_id, order_id)
            raise AssertionError(
                "Closed restaurant unexpectedly accepted the order."
            )
        except ValueError as error:
            print("Closed restaurant rejected:")
            print(error)

        print("\nSUCCESS: Closed restaurant cannot accept a placed order.")

    finally:
        connection.execute(
            "UPDATE restaurants SET is_open = ? WHERE id = ?",
            (restaurant["is_open"], restaurant_id),
        )
        connection.execute(
            "DELETE FROM orders WHERE id = ?",
            (order_id,),
        )
        connection.commit()
        connection.close()


if __name__ == "__main__":
    main()