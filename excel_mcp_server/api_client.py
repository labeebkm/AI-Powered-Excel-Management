from __future__ import annotations

import asyncio
from typing import Any

import httpx

from config import (
    API_BASE_URL,
    API_PASSWORD,
    API_USERNAME,
    REQUEST_TIMEOUT,
)


access_token: str | None = None


async def login() -> str:
    """
    Log in to FastAPI and get a JWT access token.
    """

    global access_token

    url = f"{API_BASE_URL}/auth/login"

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        response = await client.post(
            url=url,
            data={
                "username": API_USERNAME,
                "password": API_PASSWORD,
            },
        )

    response.raise_for_status()

    response_data = response.json()
    token = response_data.get("access_token")

    if not token:
        raise RuntimeError(
            "Login succeeded, but no access token was returned."
        )

    access_token = token
    return token


async def get_auth_headers() -> dict[str, str]:
    """
    Create the Authorization header for protected endpoints.
    """

    global access_token

    if access_token is None:
        await login()

    return {
        "Authorization": f"Bearer {access_token}",
    }


async def send_request(
    method: str,
    endpoint: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """
    Send an authenticated HTTP request to FastAPI.

    If the JWT has expired, log in again and retry once.
    """

    global access_token

    url = f"{API_BASE_URL}{endpoint}"
    headers = await get_auth_headers()

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        response = await client.request(
            method=method,
            url=url,
            json=payload,
            headers=headers,
        )

        # Token may be expired or invalid.
        if response.status_code == 401:
            access_token = None

            await login()
            headers = await get_auth_headers()

            response = await client.request(
                method=method,
                url=url,
                json=payload,
                headers=headers,
            )

    response.raise_for_status()
    return response.json()


async def add_data_api(
    row: int,
    column: int,
    data: str,
) -> dict[str, Any]:
    return await send_request(
        method="POST",
        endpoint="/addData",
        payload={
            "row": row,
            "column": column,
            "data": data,
        },
    )


async def add_data_range_api(
    cell_range: str,
    data: list[str],
) -> dict[str, Any]:
    return await send_request(
        method="POST",
        endpoint="/addDataRange",
        payload={
            "cell_range": cell_range,
            "data": data,
        },
    )


async def delete_cell_data_api(
    cell: str,
) -> dict[str, Any]:
    return await send_request(
        method="DELETE",
        endpoint="/deleteCellData",
        payload={
            "cell": cell,
        },
    )


async def delete_cell_range_api(
    cell_range: str,
) -> dict[str, Any]:
    return await send_request(
        method="DELETE",
        endpoint="/deleteCellRange",
        payload={
            "cell_range": cell_range,
        },
    )


if __name__ == "__main__":
    result = asyncio.run(
        add_data_api(
            row=5,
            column=5,
            data="sample data",
        )
    )

    print(result)











































# from typing import Any
# import asyncio
# import httpx

# from config import API_BASE_URL, REQUEST_TIMEOUT

# async def send_request(method: str, endpoint: str, payload: dict[str, Any]):
#     """ In this, we will send http requeist to fastapi"""

#     url = f"{API_BASE_URL}{endpoint}"

#     async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
#         response = await client.request(
#             method=method,
#             url=url,
#             json=payload,
#         )

#     print(response.raise_for_status())
#     return response.json()


# async def add_data_api(row: int, column: int, data: str):
#     return await send_request(
#         method="POST",
#         endpoint="/addData",
#         payload={
#             "row": row,
#             "column": column,
#             "data": data,
#         },
#     )

# async def add_data_range_api(cell_range: str, data: list[str]):
#     return await send_request(
#         method="POST",
#         endpoint="/addDataRange",
#         payload={
#             "cell_range": cell_range,
#             "data": data,
#         },
#     )

# async def delete_cell_data_api(cell: str):
#     return await send_request(
#         method="DELETE",
#         endpoint="/deleteCellData",
#         payload={
#             "cell": cell,
#         },
#     )

# async def delete_cell_range_api(cell_range: str):
#     return await send_request(
#         method="DELETE",
#         endpoint="/deleteCellRange",
#         payload={
#             "cell_range": cell_range,
#         },
#     )

# if __name__ == "__main__":
#     result = asyncio.run(
#         add_data_api(5, 5, "sample data")
#     )

#     print(result)
