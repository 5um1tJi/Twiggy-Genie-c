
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
        try:
            await client.call_tool(
                "search_restaurants",
                {"min_rating": 6},
            )
        except Exception as error:
            print("Invalid rating rejected:")
            print(error)
            print("\nSUCCESS: Pydantic rejected rating 6.")
        else:
            raise AssertionError(
                "Validation failure: Rating 6 was accepted."
            )


if __name__ == "__main__":
    asyncio.run(main())
