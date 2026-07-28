from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from excel_api.auth import (
    User,
    authenticate_user,
    create_access_token,
    get_active_user,
)
from excel_api.models import (
    AddDataRangeRequest,
    AddDataRequest,
    DeleteCellDataRequest,
    DeleteCellRangeRequest,
    TokenResponse,
)
from excel_api.services import (
    add_data as add_data_service,
    add_data_range as add_data_range_service,
    delete_cell_data as delete_cell_data_service,
    delete_cell_range as delete_cell_range_service,
)


app = FastAPI(
    title="Excel API",
    description="Excel manipulation API protected with JWT authentication.",
)


EXCEL_FILE = Path(__file__).parent / "files" / "data.xlsx"


@app.post(
    "/auth/login",
    response_model=TokenResponse,
    tags=["Authentication"],
)
async def login(
    form_data: Annotated[
        OAuth2PasswordRequestForm,
        Depends(),
    ],
) -> TokenResponse:
    """
    Validate the username and password and return a JWT access token.
    """

    user = authenticate_user(
        username=form_data.username,
        password=form_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        subject=user.username,
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )


@app.get(
    "/auth/me",
    response_model=User,
    tags=["Authentication"],
)
async def read_current_user(
    current_user: Annotated[
        User,
        Depends(get_active_user),
    ],
) -> User:
    """
    Return the currently authenticated user.
    """

    return current_user


@app.post(
    "/addData",
    tags=["Excel"],
)
async def add_data_api(
    request: AddDataRequest,
    current_user: Annotated[
        User,
        Depends(get_active_user),
    ],
) -> Any:
    """
    Add data to one Excel cell.
    """

    return add_data_service(
        EXCEL_FILE,
        request.row,
        request.column,
        request.data,
    )


@app.post(
    "/addDataRange",
    tags=["Excel"],
)
async def add_data_range_api(
    request: AddDataRangeRequest,
    current_user: Annotated[
        User,
        Depends(get_active_user),
    ],
) -> Any:
    """
    Add multiple values to an Excel cell range.
    """

    return add_data_range_service(
        EXCEL_FILE,
        request.cell_range,
        request.data,
    )


@app.delete(
    "/deleteCellData",
    tags=["Excel"],
)
async def delete_cell_data_api(
    request: DeleteCellDataRequest,
    current_user: Annotated[
        User,
        Depends(get_active_user),
    ],
) -> Any:
    """
    Delete the value stored in one Excel cell.
    """

    return delete_cell_data_service(
        EXCEL_FILE,
        request.cell,
    )


@app.delete(
    "/deleteCellRange",
    tags=["Excel"],
)
async def delete_cell_range_api(
    request: DeleteCellRangeRequest,
    current_user: Annotated[
        User,
        Depends(get_active_user),
    ],
) -> Any:
    """
    Delete all values stored inside an Excel cell range.
    """

    return delete_cell_range_service(
        EXCEL_FILE,
        request.cell_range,
    )