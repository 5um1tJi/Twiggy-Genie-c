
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
        # D0001 costs ₹343. Six units total ₹2,058.
        await client.call_tool(
            "add_to_cart",
            {"menu_item_id": "D0001", "quantity": 6},
        )

        preview = await client.call_tool("preview_order", {})
        confirmation_id = preview.structured_content["confirmation_id"]

        print("Preview total:", preview.structured_content["total_inr"])

        # First attempt: explicit confirmation is not provided.
        try:
            await client.call_tool(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "high_value_confirmed": False,
                },
            )
        except Exception as error:
            print("\nOrder rejected without explicit confirmation:")
            print(error)
        else:
            raise AssertionError(
                "Security failure: High-value order was accepted without confirmation."
            )

        # Second attempt: user explicitly confirms the high-value order.
        result = await client.call_tool(
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "high_value_confirmed": True,
            },
        )

        print("\nOrder placed after explicit confirmation:")
        print(result.structured_content)
        print("\nSUCCESS: High-value confirmation safeguard works.")


if __name__ == "__main__":
    asyncio.run(main())
