
import sqlite3
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Database file location
DATABASE_PATH = PROJECT_ROOT / "data" / "twiggy.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    city TEXT NOT NULL,
    address TEXT,
    lat REAL,
    lng REAL,
    diet TEXT NOT NULL
        CHECK (diet IN ('veg', 'jain', 'eggetarian', 'nonveg')),
    allergens_json TEXT NOT NULL DEFAULT '[]',
    default_budget INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS restaurants (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    cuisine TEXT,
    rating REAL,
    is_open INTEGER NOT NULL DEFAULT 1
        CHECK (is_open IN (0, 1)),
    lat REAL,
    lng REAL,
    description TEXT,
    open_hours TEXT,
    price_band INTEGER
);


CREATE TABLE IF NOT EXISTS menu_items (
    id TEXT PRIMARY KEY,
    restaurant_id TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    price_inr INTEGER NOT NULL CHECK (price_inr >= 0),
    diet_tag TEXT NOT NULL
        CHECK (diet_tag IN ('veg', 'egg', 'nonveg')),
    is_jain INTEGER NOT NULL DEFAULT 0
        CHECK (is_jain IN (0, 1)),
    allergens_json TEXT NOT NULL DEFAULT '[]',
    spice_level INTEGER,
    prep_mins INTEGER,
    is_available INTEGER NOT NULL DEFAULT 1
        CHECK (is_available IN (0, 1)),

    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id)
);


CREATE TABLE IF NOT EXISTS carts (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL UNIQUE,
    restaurant_id TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id),
    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id)
);


CREATE TABLE IF NOT EXISTS cart_items (
    id TEXT PRIMARY KEY,
    cart_id TEXT NOT NULL,
    menu_item_id TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_inr INTEGER NOT NULL CHECK (unit_price_inr >= 0),

    UNIQUE (cart_id, menu_item_id),

    FOREIGN KEY (cart_id)
        REFERENCES carts(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id)
        REFERENCES menu_items(id)
);


CREATE TABLE IF NOT EXISTS order_confirmations (
    confirmation_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    cart_hash TEXT NOT NULL,
    total_inr INTEGER NOT NULL CHECK (total_inr >= 0),
    high_value_confirmed INTEGER NOT NULL DEFAULT 0
        CHECK (high_value_confirmed IN (0, 1)),
    expires_at TEXT NOT NULL,
    used_at TEXT,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
);


CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    restaurant_id TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (
            status IN (
                'PLACED',
                'ACCEPTED',
                'PREPARING',
                'OUT_FOR_DELIVERY',
                'DELIVERED',
                'CANCELLED'
            )
        ),
    total_inr INTEGER NOT NULL CHECK (total_inr >= 0),
    eta_mins INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id),
    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id)
);


CREATE TABLE IF NOT EXISTS order_items (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    menu_item_id TEXT NOT NULL,
    name_snapshot TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_inr INTEGER NOT NULL CHECK (unit_price_inr >= 0),

    FOREIGN KEY (order_id)
        REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id)
        REFERENCES menu_items(id)
);
"""


def initialize_database(db_path=DATABASE_PATH):
    """Create the database and all required tables."""

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized successfully: {DATABASE_PATH}")
