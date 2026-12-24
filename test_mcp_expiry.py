
import asyncio
import sqlite3
from datetime import datetime, timedelta, timezone

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

from app.domain.user_service import create_evaluation_user
from app.db.connection import get_connection


async def main():

    token = create_evaluation_user(
        diet="veg",
        allergens=[],
        city="Bengaluru",
        budget=500,
    )

    transport = StreamableHttpTransport(
        url="http://127.0.0.1:8000/mcp",
        headers={"Authorization": f"Bearer {token}"},
    )

    async with Client(transport) as client:

        # 1. Add an item to the cart.
        await client.call_tool(
            "add_to_cart",
            {
                "menu_item_id": "D0001",
                "quantity": 1,
            },
        )

        # 2. Generate a valid preview.
        preview = await client.call_tool(
            "preview_order",
            {},
        )

        confirmation_id = preview.structured_content["confirmation_id"]

        # 3. Manually expire the confirmation in SQLite.
        connection = get_connection()

        try:
            expired_time = (
                datetime.now(timezone.utc) - timedelta(minutes=1)
            ).isoformat()

            connection.execute(
                """
                UPDATE order_confirmations
                SET expires_at = ?
                WHERE confirmation_id = ?
                """,
                (expired_time, confirmation_id),
            )

            connection.commit()

        finally:
            connection.close()

        print("Confirmation manually expired.")

        # 4. Attempt to place the order.
        try:
            await client.call_tool(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "high_value_confirmed": False,
                },
            )

            raise AssertionError(
                "Security failure: Expired confirmation was accepted."
            )

        except Exception as error:
            if isinstance(error, AssertionError):
                raise

            print("\nExpired confirmation rejected:")
            print(error)

            print("\nSUCCESS: Expired confirmation cannot place an order.")


if __name__ == "__main__":
    asyncio.run(main())
