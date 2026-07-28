from __future__ import annotations

import json
from typing import Any

from excel_mcp_client.client import ExcelMCPClient
from excel_mcp_client.llm_config import GROQ_MODEL, llm_client
from excel_mcp_client.prompts import SYSTEM_PROMPT
from groq import BadRequestError

class ExcelAgent:
    def __init__(self, mcp_client: ExcelMCPClient) -> None:
        self.mcp_client = mcp_client

    async def get_llm_tools(self) -> list[dict[str, Any]]:
        """
        Discover MCP tools and convert them into the tool format
        expected by Groq's chat completion API.
        """

        mcp_tools = await self.mcp_client.list_tools()

        llm_tools: list[dict[str, Any]] = []

        for tool in mcp_tools:
            llm_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    },
                }
            )

        return llm_tools

    @staticmethod
    def format_tool_result(tool_result: Any) -> str:
        """
        Convert an MCP tool result into text that can be sent to the LLM.
        """

        content_items = getattr(tool_result, "content", None)

        if not content_items:
            return str(tool_result)

        result_parts: list[str] = []

        for item in content_items:
            text = getattr(item, "text", None)

            if text is not None:
                result_parts.append(text)
            else:
                result_parts.append(str(item))

        return "\n".join(result_parts)

    async def run(self, user_message: str) -> str:
        """
        Process one user request using the LLM and available MCP tools.
        """

        tools = await self.get_llm_tools()

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_message,
            },
        ]

        max_agent_iterations = 5
        max_llm_retries = 2

        for _ in range(max_agent_iterations):
            response = None

            # Retry when Groq generates an invalid tool-call format.
            for attempt in range(max_llm_retries):
                try:
                    response = await llm_client.chat.completions.create(
                        model=GROQ_MODEL,
                        messages=messages,
                        tools=tools,
                        tool_choice="auto",
                    )
                    break

                except BadRequestError as exc:
                    print(
                        f"Groq tool-calling error "
                        f"(attempt {attempt + 1}/{max_llm_retries}):"
                    )
                    print(exc)

                    if attempt == max_llm_retries - 1:
                        return (
                            "The language model generated an invalid tool call "
                            "after multiple attempts. No Excel operation was performed."
                        )

            assistant_message = response.choices[0].message

            # No tool call means the LLM has produced its final answer.
            if not assistant_message.tool_calls:
                return assistant_message.content or "No response was generated."

            # Add the assistant tool-call message to the conversation.
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tool_call.id,
                            "type": "function",
                            "function": {
                                "name": tool_call.function.name,
                                "arguments": tool_call.function.arguments,
                            },
                        }
                        for tool_call in assistant_message.tool_calls
                    ],
                }
            )

            # Execute each requested MCP tool.
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name

                try:
                    tool_arguments = json.loads(
                        tool_call.function.arguments
                    )
                except json.JSONDecodeError:
                    return (
                        f"The language model generated invalid arguments "
                        f"for the tool '{tool_name}'."
                    )

                try:
                    tool_result = await self.mcp_client.call_tool(
                        tool_name=tool_name,
                        arguments=tool_arguments,
                    )
                except Exception as exc:
                    return f"The MCP tool '{tool_name}' failed: {exc}"

                formatted_result = self.format_tool_result(tool_result)

                # Stop immediately when MCP reports an error.
                if getattr(tool_result, "isError", False):
                    return (
                        f"The Excel operation failed while calling "
                        f"'{tool_name}': {formatted_result}"
                    )

                # Send the MCP result back to the LLM.
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_name,
                        "content": formatted_result,
                    }
                )

        return (
            "The agent stopped because it reached the maximum "
            "number of tool-calling iterations."
        )


