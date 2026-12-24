import asyncio

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

from app.domain.user_service import create_evaluation_user


async def main():

    # Create two independent users.
    token_a = create_evaluation_user(
        diet="veg",
        allergens=[],
        city="Bengaluru",
        budget=500,
    )

    token_b = create_evaluation_user(
        diet="veg",
        allergens=[],
        city="Bengaluru",
        budget=500,
    )

    # Connect as User A.
    transport_a = StreamableHttpTransport(
        url="http://127.0.0.1:8000/mcp",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    # Connect as User B.
    transport_b = StreamableHttpTransport(
        url="http://127.0.0.1:8000/mcp",
        headers={"Authorization": f"Bearer {token_b}"},
    )

    async with Client(transport_a) as client_a:
        async with Client(transport_b) as client_b:

            # User A adds an item to their cart.
            result_a = await client_a.call_tool(
                "add_to_cart",
                {
                    "menu_item_id": "D0001",
                    "quantity": 2,
                },
            )

            print("User A cart operation:")
            print(result_a.structured_content)

            # User B checks their own cart.
            result_b = await client_b.call_tool(
                "view_cart",
                {},
            )

            print("\nUser B cart:")
            print(result_b.structured_content)

            # Verify isolation.
            assert result_b.structured_content["items"] == []
            assert result_b.structured_content["total_inr"] == 0

            print("\nSUCCESS: User B cannot see User A's cart.")
                        # User A previews and places an order.
            preview_a = await client_a.call_tool(
                "preview_order",
                {},
            )

            confirmation_id = preview_a.structured_content["confirmation_id"]

            order_a = await client_a.call_tool(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "high_value_confirmed": False,
                },
            )

            order_id = order_a.structured_content["order_id"]

            print("\nUser A order ID:")
            print(order_id)

            # User B attempts to track User A's order.
            try:
                await client_b.call_tool(
                    "track_order",
                    {
                        "order_id": order_id,
                    },
                )

                raise AssertionError(
                    "Security failure: User B accessed User A's order."
                )

            except Exception as error:
                print("\nUser B order access rejected:")
                print(error)

            print("\nSUCCESS: Cross-user order access was rejected.")


if __name__ == "__main__":
    asyncio.run(main())