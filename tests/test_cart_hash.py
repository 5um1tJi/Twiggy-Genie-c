import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.domain.cart_service import generate_cart_hash
from app.db.connection import get_connection

USER_ID = "13e7b396-3927-429d-9d81-e7db5af0e7f5"

# 1. Generate the original hash
original_hash = generate_cart_hash(USER_ID)

# 2. Modify the quantity of an existing cart item
connection = get_connection()

try:
    connection.execute(
        """
        UPDATE cart_items
        SET quantity = quantity + 1
        WHERE cart_id = (
            SELECT id FROM carts WHERE user_id = ?
        )
        AND id = (
            SELECT ci.id
            FROM cart_items ci
            JOIN carts c ON c.id = ci.cart_id
            WHERE c.user_id = ?
            LIMIT 1
        )
        """,
        (USER_ID, USER_ID),
    )
    connection.commit()

finally:
    connection.close()

# 3. Generate the new hash
modified_hash = generate_cart_hash(USER_ID)

print("Original hash:", original_hash)
print("Modified hash:", modified_hash)

assert original_hash != modified_hash, "Hash did not change!"

print("SUCCESS: Cart modification detected!")