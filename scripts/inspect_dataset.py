
import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

# Find the project root automatically
PROJECT_ROOT = Path(__file__).resolve().parents[1]

ZIP_PATH = PROJECT_ROOT / "data" / "raw" / "twiggy_genie_v1.zip"

DATASET_PREFIX = "twiggy_genie_v1/"


def load_json(archive, filename):
    """Read a JSON file directly from the ZIP archive."""
    path = DATASET_PREFIX + filename

    with archive.open(path) as file:
        return json.load(file)


def inspect_records(name, records):
    """Inspect records, fields, types, missing values and duplicate IDs."""

    print("\n" + "=" * 65)
    print(f"DATASET: {name.upper()}")
    print("=" * 65)

    print(f"Total records: {len(records)}")

    if not records:
        print("Dataset is empty!")
        return

    print("\nFields and data types:")

    fields = list(records[0].keys())

    for field in fields:
        types = Counter(
            type(record.get(field)).__name__
            for record in records
        )

        missing = sum(
            record.get(field) is None
            or record.get(field) == ""
            for record in records
        )

        print(
            f"  {field:20} "
            f"Types: {dict(types)} "
            f"Missing: {missing}"
        )

    # Check duplicate IDs
    ids = [record.get("id") for record in records]

    duplicate_ids = [
        item for item, count in Counter(ids).items()
        if count > 1
    ]

    print("\nDuplicate IDs:", duplicate_ids or "None")

    print("\nFirst record:")
    print(json.dumps(records[0], indent=4, ensure_ascii=False))


def inspect_csv(archive, filename, json_records):
    """Compare CSV headers and row counts with JSON data."""

    path = DATASET_PREFIX + filename

    with archive.open(path) as file:
        content = io.TextIOWrapper(file, encoding="utf-8-sig")
        reader = csv.DictReader(content)

        csv_records = list(reader)
        headers = reader.fieldnames

    print("\n" + "-" * 65)
    print(f"CSV CHECK: {filename}")
    print("-" * 65)

    print("CSV headers:", headers)
    print("CSV records:", len(csv_records))
    print("JSON records:", len(json_records))

    if len(csv_records) == len(json_records):
        print("Record count matches: YES")
    else:
        print("Record count matches: NO")

    json_fields = list(json_records[0].keys()) if json_records else []

    print("Fields match:", set(headers or []) == set(json_fields))


def main():

    print("=" * 65)
    print("TWIGGY GENIE - DATASET INSPECTION")
    print("=" * 65)

    if not ZIP_PATH.exists():
        print(f"ERROR: Dataset ZIP not found at:\n{ZIP_PATH}")
        return

    print(f"\nDataset location: {ZIP_PATH}")

    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as archive:

            restaurants = load_json(archive, "restaurants.json")
            dishes = load_json(archive, "dishes.json")
            intents = load_json(archive, "intents.json")

            inspect_records("Restaurants", restaurants)
            inspect_records("Dishes", dishes)
            inspect_records("Intents", intents)

            inspect_csv(
                archive,
                "restaurants.csv",
                restaurants
            )

            inspect_csv(
                archive,
                "dishes.csv",
                dishes
            )

            # Check restaurant references in dishes
            restaurant_ids = {
                restaurant["id"]
                for restaurant in restaurants
            }

            dish_restaurant_ids = {
                dish["restaurant_id"]
                for dish in dishes
            }

            missing_restaurants = (
                dish_restaurant_ids - restaurant_ids
            )

            print("\n" + "=" * 65)
            print("RELATIONSHIP CHECKS")
            print("=" * 65)

            print(
                "Restaurant IDs referenced by dishes:",
                len(dish_restaurant_ids)
            )

            print(
                "Missing restaurant references:",
                missing_restaurants or "None"
            )

            dish_counts = Counter(
                dish["restaurant_id"]
                for dish in dishes
            )

            incorrect_counts = {
                restaurant_id: count
                for restaurant_id, count in dish_counts.items()
                if count != 25
            }

            print(
                "Restaurants without exactly 25 dishes:",
                incorrect_counts or "None"
            )

            print("\nDish diet distribution:")

            print(
                dict(Counter(
                    dish["veg_type"]
                    for dish in dishes
                ))
            )

            print("\nRestaurant city distribution:")

            print(
                dict(Counter(
                    restaurant["city"]
                    for restaurant in restaurants
                ))
            )

            print("\nTOTAL INTENTS:", len(intents))

            print("\n" + "=" * 65)
            print("INSPECTION COMPLETED")
            print("=" * 65)

    except Exception as error:
        print(f"\nINSPECTION FAILED: {error}")
        raise


if __name__ == "__main__":
    main()
