from __future__ import annotations
import sys
from contextlib import AsyncExitStack
from typing import Any
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ExcelMCPClient:
    def __init__(self) -> None:
        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()

    async def connect(self) -> None:
        """
        Start the Excel MCP server as a subprocess and establish
        an MCP client session through stdio.
        """

        server_params = StdioServerParameters(
            command=sys.executable,
            args=[
                "excel_mcp_server/mcp_server.py",
            ],
        )

        read_stream, write_stream = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )

        await self.session.initialize()

    async def list_tools(self) -> list[Any]:
        """
        Retrieve all tools exposed by the MCP server dynamically.
        """

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        tools_result = await self.session.list_tools()
        return list(tools_result.tools)

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> Any:
        """
        Invoke an MCP tool using its name and arguments.
        """

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        return await self.session.call_tool(
            name=tool_name,
            arguments=arguments,
        )

    async def close(self) -> None:
        """
        Close the MCP session and stop the server subprocess.
        """

        await self.exit_stack.aclose()
        self.session = None

