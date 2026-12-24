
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
        # 1. Add one item to the cart.
        await client.call_tool(
            "add_to_cart",
            {"menu_item_id": "D0001", "quantity": 1},
        )

        # 2. Generate a preview and save its confirmation ID.
        preview = await client.call_tool("preview_order", {})
        confirmation_id = preview.structured_content["confirmation_id"]

        print("Original preview generated.")

        # 3. Change the cart after the preview.
        await client.call_tool(
            "add_to_cart",
            {"menu_item_id": "D0001", "quantity": 1},
        )

        print("Cart modified after preview.")

        # 4. Try placing the order using the old confirmation.
        try:
            await client.call_tool(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "high_value_confirmed": False,
                },
            )
        except Exception as error:
            print("\nOld confirmation rejected:")
            print(error)
            print("\nSUCCESS: Cart changes invalidate old confirmations.")
        else:
            raise AssertionError(
                "Security failure: Order placed using an outdated confirmation."
            )


if __name__ == "__main__":
    asyncio.run(main())
