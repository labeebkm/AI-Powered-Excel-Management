from __future__ import annotations

import asyncio

from excel_mcp_client.agent import ExcelAgent
from excel_mcp_client.client import ExcelMCPClient


async def main() -> None:
    """
    Entry point for the Excel MCP Agent.
    """

    client = ExcelMCPClient()

    try:
        print("Connecting to Excel MCP Server...")

        await client.connect()

        print("Connected successfully.\n")

        agent = ExcelAgent(client)

        while True:
            user_input = input("You: ").strip()

            if user_input.lower() in {
                "exit",
                "quit",
            }:
                break

            response = await agent.run(user_input)

            print(f"\nAgent: {response}\n")

    finally:
        await client.close()
        print("MCP Client disconnected.")


if __name__ == "__main__":
    asyncio.run(main())