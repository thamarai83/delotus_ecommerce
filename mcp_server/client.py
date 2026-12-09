import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from backend.security import sign_session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SERVER_PATH = PROJECT_ROOT / "mcp_server" / "server.py"


async def call_tool(
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    session_id: str | None = None,
) -> Any:
    environment = dict(os.environ)
    if session_id:
        environment.update({
            "DE_LOTUS_SESSION_ID": session_id,
            "DE_LOTUS_SESSION_SIGNATURE": sign_session(session_id),
        })
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        cwd=str(PROJECT_ROOT),
        env={**environment, "DISABLE_SQLALCHEMY_CEXT": "1"},
    )
    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments or {})

            if result.isError:
                raise RuntimeError(
                    "MCP tool invocation failed: "
                    + " ".join(
                        getattr(item, "text", str(item))
                        for item in result.content
                    )
                )

            text = "".join(
                getattr(item, "text", "")
                for item in result.content
            )
            return json.loads(text) if text else None


async def list_tools() -> list[str]:
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        cwd=str(PROJECT_ROOT),
        env={**os.environ, "DISABLE_SQLALCHEMY_CEXT": "1"},
    )
    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools = await session.list_tools()
            return [tool.name for tool in tools.tools]


def call_tool_sync(
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    session_id: str | None = None,
) -> Any:
    return asyncio.run(call_tool(tool_name, arguments, session_id))


def main() -> None:
    names = asyncio.run(list_tools())
    print(json.dumps({"tools": names}, indent=2))


if __name__ == "__main__":
    main()
