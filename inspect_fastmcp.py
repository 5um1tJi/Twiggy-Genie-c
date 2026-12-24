
import inspect

from fastmcp.server.http import create_streamable_http_app
from app.mcp.server import mcp

print("========== MCP SERVER AUTH ==========")
print("Auth provider:", mcp.auth)
print("Auth provider type:", type(mcp.auth))

print("\n========== HTTP APP CREATION ==========")
print(inspect.getsource(create_streamable_http_app))

print("\n========== AUTH MIDDLEWARE ==========")
if mcp.auth is not None:
    middleware = mcp.auth.get_middleware()

    for item in middleware:
        print(item)
