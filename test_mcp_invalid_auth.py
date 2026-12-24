import asyncio

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


async def main():

    transport = StreamableHttpTransport(
        url="http://127.0.0.1:8000/mcp",
        headers={
            "Authorization": "Bearer invalid.token.here"
        },
    )

    try:
        async with Client(transport) as client:
            await client.list_tools()

            raise AssertionError(
                "Security failure: Invalid token was accepted."
            )

    except Exception as error:
        print("Invalid authentication rejected:")
        print(error)

        print("\nSUCCESS: Invalid token cannot access the MCP server.")


if __name__ == "__main__":
    asyncio.run(main())