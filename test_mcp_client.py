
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
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    async with Client(transport) as client:
        print("Connected to Twiggy MCP server!")

        tools = await client.list_tools()

        print("\nAvailable MCP tools:")

        for tool in tools:
            print("-", tool.name)

        # This is outside the for loop.
        result = await client.call_tool(
            "search_restaurants",
            {
                "city": "Bengaluru",
                "open_only": True,
            },
        )

        print("\nRestaurant search result:")
        print(result)
                # Call get_menu using a restaurant ID from the search result.
        menu_result = await client.call_tool(
            "get_menu",
            {
                "restaurant_id": "R001",
            },
        )

        print("\nRestaurant menu result:")
        print(menu_result)
        # Add a menu item to the cart.
        cart_result = await client.call_tool(
            "add_to_cart",
            {
                "menu_item_id": "D0001",
                "quantity": 2,
            },
        )

        print("\nAdd to cart result:")
        print(cart_result)


if __name__ == "__main__":
    asyncio.run(main())
