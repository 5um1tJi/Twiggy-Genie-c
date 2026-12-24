import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.connection import get_connection
from app.domain.user_service import create_evaluation_user
from app.core.security import verify_access_token
from app.domain.cart_service import add_to_cart, preview_order, place_order
from app.domain.order_service import advance_order_status


token = create_evaluation_user(
    diet="veg",
    allergens=[],
    city="Bengaluru",
    budget=500,
)

user_id = verify_access_token(token)

add_to_cart(user_id, "D0001", 1)
preview = preview_order(user_id)

order = place_order(user_id, preview["confirmation_id"])

result = advance_order_status(user_id, order["order_id"])

print(result)

assert result["current_status"] == "ACCEPTED"

print("\nSUCCESS: Open restaurant accepted the order.")