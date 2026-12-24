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

        # Test 1: Quantity cannot be zero
        try:
            await client.call_tool(
                "add_to_cart",
                {
                    "menu_item_id": "D0001",
                    "quantity": 0,
                },
            )
            raise AssertionError("Quantity 0 was unexpectedly accepted.")

        except Exception as error:
            if isinstance(error, AssertionError):
                raise

            print("Invalid quantity rejected:")
            print(error)

        # Test 2: Rating cannot exceed 5
        try:
            await client.call_tool(
                "search_restaurants",
                {
                    "city": "Bengaluru",
                    "min_rating": 6,
                },
            )
            raise AssertionError("Rating 6 was unexpectedly accepted.")

        except Exception as error:
            if isinstance(error, AssertionError):
                raise

            print("\nInvalid rating rejected:")
            print(error)

        print("\nSUCCESS: Both invalid inputs were rejected.")


if __name__ == "__main__":
    asyncio.run(main())