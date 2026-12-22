
import json
import sqlite3
import zipfile
from pathlib import Path


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

ZIP_PATH = PROJECT_ROOT / "data" / "raw" / "twiggy_genie_v1.zip"
DATABASE_PATH = PROJECT_ROOT / "data" / "twiggy.db"

ARCHIVE_PREFIX = "twiggy_genie_v1/"


# --------------------------------------------------
# 2. Read JSON files directly from ZIP
# --------------------------------------------------

def read_json_from_zip(archive, filename):
    file_path = ARCHIVE_PREFIX + filename

    with archive.open(file_path) as file:
        return json.load(file)


# --------------------------------------------------
# 3. Load restaurants
# --------------------------------------------------

def load_restaurants(connection, restaurants):

    query = """
        INSERT OR IGNORE INTO restaurants (
            id,
            name,
            city,
            cuisine,
            rating,
            is_open,
            lat,
            lng,
            description,
            open_hours,
            price_band
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    rows = []

    for restaurant in restaurants:
        rows.append((
            restaurant["id"],
            restaurant["name"],
            restaurant["city"],
            restaurant["cuisine"],
            restaurant["rating"],
            int(restaurant["is_open"]),
            restaurant["lat"],
            restaurant["lng"],
            restaurant["description"],
            restaurant["open_hours"],
            restaurant["price_band"],
        ))

    connection.executemany(query, rows)

    print(f"Restaurant records processed: {len(rows)}")


# --------------------------------------------------
# 4. Load dishes as menu items
# --------------------------------------------------

def load_menu_items(connection, dishes):

    query = """
        INSERT OR IGNORE INTO menu_items (
            id,
            restaurant_id,
            name,
            description,
            price_inr,
            diet_tag,
            is_jain,
            allergens_json,
            spice_level,
            prep_mins,
            is_available
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    rows = []

    for dish in dishes:
        rows.append((
            dish["id"],
            dish["restaurant_id"],
            dish["name"],
            None,
            dish["price"],
            dish["veg_type"],
            int(dish["jain_friendly"]),
            json.dumps(dish["allergens"]),
            dish["spice_level"],
            dish["prep_minutes"],
            1,
        ))

    connection.executemany(query, rows)

    print(f"Menu item records processed: {len(rows)}")


# --------------------------------------------------
# 5. Main function
# --------------------------------------------------

def main():

    if not ZIP_PATH.exists():
        raise FileNotFoundError(f"Dataset ZIP not found: {ZIP_PATH}")

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")

    with zipfile.ZipFile(ZIP_PATH, "r") as archive:

        restaurants = read_json_from_zip(
            archive, "restaurants.json"
        )

        dishes = read_json_from_zip(
            archive, "dishes.json"
        )

    print(f"Restaurants found in ZIP: {len(restaurants)}")
    print(f"Dishes found in ZIP: {len(dishes)}")

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        load_restaurants(connection, restaurants)
        load_menu_items(connection, dishes)

    print("\nDataset loading completed successfully!")


if __name__ == "__main__":
    main()
