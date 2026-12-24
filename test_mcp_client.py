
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
        print("\nMCP TOOL SCHEMAS:")
        for tool in tools:
            print(f"\nTool: {tool.name}")
            print(tool.input_schema)
        print("\nAvailable MCP tools:")

        for tool in tools:
            print("-", tool.name)
        print("\nEXPOSED INPUT SCHEMAS:")
        for tool in tools:
            print(f"\n{tool.name}:")
            print(tool.input_schema)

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
        # View the current user's cart.
        view_result = await client.call_tool(
            "view_cart",
            {},
        )

        print("\nView cart result:")
        print(view_result.structured_content)
        # Generate an order preview.
        preview_result = await client.call_tool(
            "preview_order",
            {},
        )

        print("\nPreview order result:")
        print(preview_result.structured_content)
        # Extract the confirmation ID from the preview.
        confirmation_id = preview_result.structured_content["confirmation_id"]

        # Place the order using that confirmation.
        order_result = await client.call_tool(
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "high_value_confirmed": False,
            },
        )

        print("\nPlace order result:")
        print(order_result.structured_content)
        # Extract the newly created order ID.
        order_id = order_result.structured_content["order_id"]

        # Track the placed order.
        track_result = await client.call_tool(
            "track_order",
            {
                "order_id": order_id,
            },
        )

        print("\nTrack order result:")
        print(track_result.structured_content)
        # Cancel the placed order.
        cancel_result = await client.call_tool(
            "cancel_order",
            {
                "order_id": order_id,
            },
        )

        print("\nCancel order result:")
        print(cancel_result.structured_content)

        # Track the order again to verify cancellation.
        updated_track_result = await client.call_tool(
            "track_order",
            {
                "order_id": order_id,
            },
        )

        print("\nOrder after cancellation:")
        print(updated_track_result.structured_content)


if __name__ == "__main__":
    asyncio.run(main())
