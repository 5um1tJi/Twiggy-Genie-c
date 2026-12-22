
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "twiggy.db"


connection = sqlite3.connect(DATABASE_PATH)
connection.row_factory = sqlite3.Row

try:
    print("\n========== DATABASE COUNTS ==========")

    tables = ["users", "restaurants", "menu_items",
              "carts", "cart_items", "order_confirmations",
              "orders", "order_items"]

    for table in tables:
        result = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()

        print(f"{table}: {result[0]}")

    print("\n========== SAMPLE RESTAURANT ==========")

    restaurant = connection.execute("""
        SELECT * FROM restaurants
        LIMIT 1
    """).fetchone()

    print(dict(restaurant))

    print("\n========== SAMPLE MENU ITEM ==========")

    dish = connection.execute("""
        SELECT * FROM menu_items
        LIMIT 1
    """).fetchone()

    print(dict(dish))

    print("\n========== DATA VALIDATION ==========")

    foreign_key_errors = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if not foreign_key_errors:
        print("Foreign key validation: PASSED")
    else:
        print("Foreign key validation: FAILED")
        for error in foreign_key_errors:
            print(tuple(error))

    if (
        connection.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 120
        and connection.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0] == 3000
        and not foreign_key_errors
    ):
        print("\nSUCCESS: Dataset verification passed!")
    else:
        print("\nERROR: Dataset verification failed!")

finally:
    connection.close()
