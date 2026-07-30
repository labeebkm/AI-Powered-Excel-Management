from __future__ import annotations

from typing import Any

from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_mcp_adapters.tools import load_mcp_tools

from excel_mcp_client.client import ExcelMCPClient
from excel_mcp_client.llm_config import (
    GROQ_API_KEY,
    GROQ_MODEL,
)
from excel_mcp_client.prompts import SYSTEM_PROMPT


class ExcelAgent:
    def __init__(self, mcp_client: ExcelMCPClient) -> None:
        """
        Create a LangChain-based Excel agent.

        The MCP client must be connected before run() is called.
        """

        self.mcp_client = mcp_client

        self.model = ChatGroq(
            api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            temperature=0,
            max_retries=2,
        )

        self.agent: Any | None = None

    async def initialize(self) -> None:
        """
        Load the tools exposed by the connected MCP server and
        create the LangChain agent.

        This is performed only once. The same agent and tools are
        reused for subsequent user requests.
        """

        if self.agent is not None:
            return

        if self.mcp_client.session is None:
            raise RuntimeError(
                "MCP client is not connected. "
                "Call client.connect() before initializing the agent."
            )

        tools = await load_mcp_tools(
            self.mcp_client.session,
            handle_tool_errors=True,
        )

        if not tools:
            raise RuntimeError(
                "No tools were discovered from the Excel MCP server."
            )

        self.agent = create_agent(
            model=self.model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )

    async def run(self, user_message: str) -> str:
        """
        Process one user request using the LangChain agent.

        LangChain manages:
        - sending messages to Groq
        - selecting MCP tools
        - executing tools
        - returning tool results to Groq
        - continuing until a final response is produced
        """

        if not user_message.strip():
            return "Please enter an Excel operation."

        try:
            await self.initialize()

            if self.agent is None:
                return "The Excel agent could not be initialized."

            result = await self.agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_message,
                        }
                    ]
                },
                config={
                    "recursion_limit": 10,
                },
            )

            messages = result.get("messages", [])

            if not messages:
                return "The agent did not generate a response."

            final_message = messages[-1]
            final_content = getattr(final_message, "content", None)

            if not final_content:
                return "The agent completed without a final response."

            if isinstance(final_content, str):
                return final_content

            return str(final_content)

        except Exception as exc:
            return f"The Excel agent failed: {exc}"







# from __future__ import annotations

# import json
# from typing import Any

# from excel_mcp_client.client import ExcelMCPClient
# from excel_mcp_client.llm_config import GROQ_MODEL, llm_client
# from excel_mcp_client.prompts import SYSTEM_PROMPT
# from groq import BadRequestError

# class ExcelAgent:
#     def __init__(self, mcp_client: ExcelMCPClient) -> None:
#         self.mcp_client = mcp_client

#     async def get_llm_tools(self) -> list[dict[str, Any]]:
#         """
#         Discover MCP tools and convert them into the tool format
#         expected by Groq's chat completion API.
#         """

#         mcp_tools = await self.mcp_client.list_tools()

#         llm_tools: list[dict[str, Any]] = []

#         for tool in mcp_tools:
#             llm_tools.append(
#                 {
#                     "type": "function",
#                     "function": {
#                         "name": tool.name,
#                         "description": tool.description or "",
#                         "parameters": tool.inputSchema,
#                     },
#                 }
#             )

#         return llm_tools

#     @staticmethod
#     def format_tool_result(tool_result: Any) -> str:
#         """
#         Convert an MCP tool result into text that can be sent to the LLM.
#         """

#         content_items = getattr(tool_result, "content", None)

#         if not content_items:
#             return str(tool_result)

#         result_parts: list[str] = []

#         for item in content_items:
#             text = getattr(item, "text", None)

#             if text is not None:
#                 result_parts.append(text)
#             else:
#                 result_parts.append(str(item))

#         return "\n".join(result_parts)

#     async def run(self, user_message: str) -> str:
#         """
#         Process one user request using the LLM and available MCP tools.
#         """

#         tools = await self.get_llm_tools()

#         messages: list[dict[str, Any]] = [
#             {
#                 "role": "system",
#                 "content": SYSTEM_PROMPT,
#             },
#             {
#                 "role": "user",
#                 "content": user_message,
#             },
#         ]

#         max_agent_iterations = 5
#         max_llm_retries = 2

#         for _ in range(max_agent_iterations):
#             response = None

#             # Retry when Groq generates an invalid tool-call format.
#             for attempt in range(max_llm_retries):
#                 try:
#                     response = await llm_client.chat.completions.create(
#                         model=GROQ_MODEL,
#                         messages=messages,
#                         tools=tools,
#                         tool_choice="auto",
#                     )
#                     break

#                 except BadRequestError as exc:
#                     print(
#                         f"Groq tool-calling error "
#                         f"(attempt {attempt + 1}/{max_llm_retries}):"
#                     )
#                     print(exc)

#                     if attempt == max_llm_retries - 1:
#                         return (
#                             "The language model generated an invalid tool call "
#                             "after multiple attempts. No Excel operation was performed."
#                         )

#             assistant_message = response.choices[0].message

#             # No tool call means the LLM has produced its final answer.
#             if not assistant_message.tool_calls:
#                 return assistant_message.content or "No response was generated."

#             # Add the assistant tool-call message to the conversation.
#             messages.append(
#                 {
#                     "role": "assistant",
#                     "content": assistant_message.content,
#                     "tool_calls": [
#                         {
#                             "id": tool_call.id,
#                             "type": "function",
#                             "function": {
#                                 "name": tool_call.function.name,
#                                 "arguments": tool_call.function.arguments,
#                             },
#                         }
#                         for tool_call in assistant_message.tool_calls
#                     ],
#                 }
#             )

#             # Execute each requested MCP tool.
#             for tool_call in assistant_message.tool_calls:
#                 tool_name = tool_call.function.name

#                 try:
#                     tool_arguments = json.loads(
#                         tool_call.function.arguments
#                     )
#                 except json.JSONDecodeError:
#                     return (
#                         f"The language model generated invalid arguments "
#                         f"for the tool '{tool_name}'."
#                     )

#                 try:
#                     tool_result = await self.mcp_client.call_tool(
#                         tool_name=tool_name,
#                         arguments=tool_arguments,
#                     )
#                 except Exception as exc:
#                     return f"The MCP tool '{tool_name}' failed: {exc}"

#                 formatted_result = self.format_tool_result(tool_result)

#                 # Stop immediately when MCP reports an error.
#                 if getattr(tool_result, "isError", False):
#                     return (
#                         f"The Excel operation failed while calling "
#                         f"'{tool_name}': {formatted_result}"
#                     )

#                 # Send the MCP result back to the LLM.
#                 messages.append(
#                     {
#                         "role": "tool",
#                         "tool_call_id": tool_call.id,
#                         "name": tool_name,
#                         "content": formatted_result,
#                     }
#                 )

#         return (
#             "The agent stopped because it reached the maximum "
#             "number of tool-calling iterations."
#         )


