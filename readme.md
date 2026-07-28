# Inside MCP insperctor:
Command : python
Arguments : excel_mcp_server/mcp_server.py
To run the mcp : mcp dev excel_mcp_server/mcp_server.py:mcp
uvicorn excel_api.main:app --reload
python -m excel_mcp_client.main


# To generate secret key:
python -c "import secrets; print(secrets.token_hex(32))"


# Assistant message will looks like this
assistant_message = {
    "role": "assistant",
    "content": None,
    "tool_calls": [
        {
            "id": "call_123",
            "function": {
                "name": "add_data",
                "arguments": '{"row":1,"column":1,"data":"Hello"}'
            }
        }
    ]
}