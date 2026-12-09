import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SERVER_PATH = PROJECT_ROOT / "mcp_server" / "server.py"

EXPECTED_TOOLS = {
    "search_catalog",
    "product_details",
    "stock_status",
    "product_price",
    "catalog_categories",
    "get_cart",
    "add_to_cart",
    "update_cart_quantity",
    "remove_from_cart",
}


def test_product_mcp_discovers_and_invokes_read_only_tools():
    async def verify():
        server = StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_PATH)],
            cwd=str(PROJECT_ROOT),
            env={**os.environ, "DISABLE_SQLALCHEMY_CEXT": "1"},
        )
        async with stdio_client(server) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                discovered = await session.list_tools()
                names = {tool.name for tool in discovered.tools}
                assert EXPECTED_TOOLS <= names

                resources = await session.list_resources()
                resource_uris = {
                    str(resource.uri)
                    for resource in resources.resources
                }
                assert "catalog://categories" in resource_uris

                prompts = await session.list_prompts()
                prompt_names = {prompt.name for prompt in prompts.prompts}
                assert "find_products" in prompt_names

                result = await session.call_tool(
                    "search_catalog",
                    {"query": "__phase2_no_match__", "limit": 3},
                )
                assert not result.isError
                assert result.structuredContent == {"result": []}

    asyncio.run(verify())
