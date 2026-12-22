
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "data" / "twiggy.db"


def get_connection():
    """
    Create and return a configured SQLite connection.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Return rows that can be accessed by column name.
    connection.row_factory = sqlite3.Row

    # Enforce foreign-key relationships.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
