
import asyncio

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

from app.domain.user_service import create_evaluation_user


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

        # 1. Add an item to the user's cart.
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

        # 3. Place the order successfully.
        first_order = await client.call_tool(
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "high_value_confirmed": False,
            },
        )

        print("First order:")
        print(first_order.structured_content)

        # 4. Attempt to reuse the same confirmation.
        try:
            await client.call_tool(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "high_value_confirmed": False,
                },
            )

            raise AssertionError(
                "Security failure: Confirmation was reused."
            )

        except Exception as error:
            if isinstance(error, AssertionError):
                raise

            print("\nConfirmation reuse rejected:")
            print(error)

            print("\nSUCCESS: Confirmation can only be used once.")


if __name__ == "__main__":
    asyncio.run(main())
