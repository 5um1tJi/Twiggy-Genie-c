import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.connection import get_connection
from app.domain.user_service import create_evaluation_user
from app.domain.cart_service import add_to_cart, preview_order, place_order
from app.domain.order_service import advance_order_status


def create_order():
    token = create_evaluation_user(
        diet="veg",
        allergens=[],
        city="Bengaluru",
        budget=500,
    )

    from app.core.security import verify_access_token
    user_id = verify_access_token(token)

    add_to_cart(user_id, "D0001", 1)

    preview = preview_order(user_id)

    return user_id, preview["confirmation_id"]


def main():
    user_id, confirmation_id = create_order()

    order = place_order(user_id, confirmation_id)

    order_id = order["order_id"]

    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE restaurants
            SET is_open = 0
            WHERE id = (
                SELECT restaurant_id
                FROM orders
                WHERE id = ?
            )
            """,
            (order_id,),
        )
        connection.commit()

    finally:
        connection.close()

    try:
        advance_order_status(user_id, order_id)
        raise AssertionError("Closed restaurant unexpectedly accepted the order.")

    except ValueError as error:
        print("Closed restaurant rejected:")
        print(error)

    print("\nSUCCESS: Closed restaurant cannot accept a placed order.")


if __name__ == "__main__":
    main()