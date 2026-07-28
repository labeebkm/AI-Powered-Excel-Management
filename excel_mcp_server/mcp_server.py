from typing import Any

from mcp.server.fastmcp import FastMCP

from api_client import (
    add_data_api,
    add_data_range_api,
    delete_cell_data_api,
    delete_cell_range_api,
)


mcp = FastMCP("Excel Data Management MCP Server")


@mcp.tool()
async def add_data(row: int, column: int, data: str) -> dict[str, Any]:
    """
    Add data to one Excel cell.

    Use this tool when a value must be inserted into a single cell
    using its row and column numbers.

    Args:
        row: Excel row number. It must start from 1.
        column: Excel column number. It must start from 1.
        data: The value to insert into the selected cell.
    """
    return await add_data_api(
        row=row,
        column=column,
        data=data,
    )

@mcp.tool()
async def add_data_range(
    cell_range: str,
    data: list[str],
) -> dict[str, Any]:
    """
    Add multiple values to an Excel cell range.

    Values are inserted into the selected cells in row-by-row order.

    Args:
        cell_range: Excel range such as A1:A5 or A1:C2.
        data: List of values to insert into the range.
    """
    return await add_data_range_api(
        cell_range=cell_range,
        data=data,
    )


@mcp.tool()
async def delete_cell_data(
    cell: str,
) -> dict[str, Any]:
    """
    Clear the value stored in one Excel cell.

    Args:
        cell: Excel cell reference, such as A14.
    """
    return await delete_cell_data_api(cell=cell)


@mcp.tool()
async def delete_cell_range(
    cell_range: str,
) -> dict[str, Any]:
    """
    Clear all values stored inside an Excel cell range.

    Args:
        cell_range: Excel range such as A1:A15 or B2:D5.
    """
    return await delete_cell_range_api(
        cell_range=cell_range,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")