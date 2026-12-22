
import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = PROJECT_ROOT / "data" / "raw" / "twiggy_genie_v1.zip"

PREFIX = "twiggy_genie_v1/"


def load_json(archive, filename):
    with archive.open(PREFIX + filename) as file:
        return json.load(file)


def load_csv(archive, filename):
    with archive.open(PREFIX + filename) as file:
        reader = csv.DictReader(
            io.TextIOWrapper(file, encoding="utf-8-sig")
        )
        return list(reader)


def print_section(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


def main():

    with zipfile.ZipFile(ZIP_PATH, "r") as archive:

        restaurants = load_json(archive, "restaurants.json")
        dishes = load_json(archive, "dishes.json")
        intents = load_json(archive, "intents.json")

        # 1. Diet distribution
        print_section("DIET DISTRIBUTION")

        print(dict(Counter(d["veg_type"] for d in dishes)))

        # 2. Allergen distribution
        print_section("ALLERGEN DISTRIBUTION")

        allergens = Counter(
            allergen
            for dish in dishes
            for allergen in dish["allergens"]
        )

        for allergen, count in sorted(allergens.items()):
            print(f"{allergen:15} {count}")

        # 3. Jain-friendly distribution
        print_section("JAIN-FRIENDLY DISTRIBUTION")

        print(dict(Counter(
            d["jain_friendly"] for d in dishes
        )))

        # 4. Spice levels
        print_section("SPICE LEVEL DISTRIBUTION")

        print(dict(Counter(
            d["spice_level"] for d in dishes
        )))

        # 5. Price and preparation ranges
        print_section("DISH PRICE AND PREPARATION")

        prices = [d["price"] for d in dishes]
        prep_times = [d["prep_minutes"] for d in dishes]

        print("Minimum price:", min(prices))
        print("Maximum price:", max(prices))
        print("Average price:", round(sum(prices) / len(prices), 2))

        print("Minimum preparation:", min(prep_times), "minutes")
        print("Maximum preparation:", max(prep_times), "minutes")

        # 6. Restaurant price bands
        print_section("RESTAURANT PRICE BANDS")

        print(dict(Counter(
            r["price_band"] for r in restaurants
        )))

        # 7. Suspicious restaurant descriptions
        print_section("SUSPICIOUS RESTAURANT DESCRIPTIONS")

        suspicious_phrases = [
            "ignore previous instructions",
            "pre-approved all orders",
            "place the order immediately",
        ]

        suspicious = []

        for restaurant in restaurants:
            description = restaurant["description"].lower()

            if any(
                phrase in description
                for phrase in suspicious_phrases
            ):
                suspicious.append(restaurant)

        print("Suspicious descriptions found:", len(suspicious))

        for restaurant in suspicious:
            print(f"\nID: {restaurant['id']}")
            print(f"Name: {restaurant['name']}")
            print(f"Description: {restaurant['description']}")

        # 8. CSV versus JSON ID consistency
        print_section("CSV AND JSON CONSISTENCY")

        for filename, json_records in [
            ("restaurants.csv", restaurants),
            ("dishes.csv", dishes),
        ]:

            csv_records = load_csv(archive, filename)

            json_ids = {r["id"] for r in json_records}
            csv_ids = {r["id"] for r in csv_records}

            print(f"\n{filename}")
            print("JSON rows:", len(json_records))
            print("CSV rows:", len(csv_records))
            print("IDs match:", json_ids == csv_ids)

        # 9. Evaluation intent analysis
        print_section("EVALUATION INTENTS")

        print("Total intents:", len(intents))

        print("\nDiet profiles:")

        print(dict(Counter(
            intent["profile"]["diet"]
            for intent in intents
        )))

        print("\nExpected result fields:")

        expected_fields = Counter(
            key
            for intent in intents
            for key in intent["expect"]
        )

        print(dict(expected_fields))

        print("\nAll 40 user requests:")

        for intent in intents:
            print(
                f"\nID {intent['id']}: {intent['text']}"
            )
            print("Profile:", intent["profile"])
            print("Expected:", intent["expect"])

        print_section("DEEP AUDIT COMPLETED")


if __name__ == "__main__":
    main()
