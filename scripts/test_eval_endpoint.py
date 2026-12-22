
import json
from urllib.request import Request, urlopen

from app.core.security import verify_access_token
from app.db.connection import get_connection


payload = {
    "diet": "veg",
    "allergens": ["peanut"],
    "city": "Bengaluru",
    "budget": 500,
}

request = Request(
    "http://127.0.0.1:8000/api/eval/token",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urlopen(request) as response:
    result = json.loads(response.read().decode("utf-8"))

    print("HTTP status:", response.status)

token = result["token"]

# Verify the token signature and extract its user ID.
user_id = verify_access_token(token)

print("Token valid:", user_id is not None)
print("User ID:", user_id)

# Verify that the user actually exists in SQLite.
connection = get_connection()

try:
    user = connection.execute(
        """
        SELECT id, city, diet, allergens_json, default_budget
        FROM users
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()

    if user:
        print("\nDatabase profile:")
        print(dict(user))
        print("\nSUCCESS: Endpoint and database verification passed!")
    else:
        print("\nERROR: Token user does not exist in database.")

finally:
    connection.close()
