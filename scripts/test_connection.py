
from app.db.connection import get_connection


connection = get_connection()

try:
    print("Database connection successful!")

    result = connection.execute(
        "SELECT COUNT(*) AS total FROM restaurants"
    ).fetchone()

    print("Total restaurants:", result["total"])

    foreign_keys = connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()[0]

    print("Foreign keys enabled:", bool(foreign_keys))

finally:
    connection.close()
