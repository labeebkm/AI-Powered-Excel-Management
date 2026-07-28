from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pydantic import BaseModel

from excel_api.models import (
    User,
    UserInDatabase,
    TokenPayload,
)

load_dotenv()


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing. Add it to the .env file."
    )


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

password_hash = PasswordHash.recommended()


DEMO_USERS: dict[str, dict[str, Any]] = {
    "admin": {
        "username": "admin",
        "hashed_password": password_hash.hash("admin123"),
        "disabled": False,
    }
}


def get_user(username: str) -> UserInDatabase | None:
    """
    Retrieve a user from the database.
    """

    user_data = DEMO_USERS.get(username)

    if user_data is None:
        return None

    return UserInDatabase(**user_data)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a plain password against its stored hash.
    """

    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def authenticate_user(
    username: str,
    password: str,
) -> UserInDatabase | None:
    """
    Verify that the username exists and the password is correct.
    """

    user = get_user(username)

    if user is None:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a signed JWT access token.
    """

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expiration = datetime.now(timezone.utc) + expires_delta

    payload = {
        "sub": subject,
        "exp": expiration,
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> User:
    """
    Validate the JWT and return the authenticated user.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )

        token_data = TokenPayload(**payload)

        if token_data.sub is None:
            raise credentials_exception

    except InvalidTokenError as exc:
        raise credentials_exception from exc

    user = get_user(token_data.sub)

    if user is None:
        raise credentials_exception

    return User(
        username=user.username,
        disabled=user.disabled,
    )


async def get_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """
    Prevent disabled users from accessing protected endpoints.
    """

    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled.",
        )

    return current_user




















































# from datetime import datetime, timedelta, timezone
# from typing import Annotated

# import jwt
# from fastapi import Depends, FastAPI, HTTPException, status
# from fastapi.security import (
#     OAuth2PasswordBearer,
#     OAuth2PasswordRequestForm,
# )
# from jwt.exceptions import InvalidTokenError
# from pydantic import BaseModel

# app = FastAPI()

# JWT_SECRET_KEY = "9ccb1a00190e6dd3a75b836e12ea3e93ec6a0303a72242fb7b8bbc5ae4f0f763"
# JWT_ALGORITHM = "HS256"
# JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 30

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# class User(BaseModel):
#     username: str
#     disabled: bool = False


# class TokenPayload(BaseModel):
#     sub: str | None = None

# users = {
#     "admin": {
#         "username": "admin",
#         "password": "admin123",
#         "disabled": False,
#     },
#     "labeeb": {
#         "username": "labeeb",
#         "password": "123456",
#         "disabled": False,
#     },
# }


# def get_user(username: str):
#     user = users.get(username)

#     if user:
#         return User(
#             username=user["username"],
#             disabled=user["disabled"],
#         )

#     return None


# def authenticate_user(
#     username: str,
#     password: str,
# ) -> User | None:

#     user = users.get(username)

#     if user is None:
#         return None

#     if user["password"] != password:
#         return None

#     return User(
#         username=user["username"],
#         disabled=user["disabled"],
#     )


# def create_access_token(
#     subject: str,
#     expires_delta: timedelta | None = None,
# ) -> str:

#     if expires_delta is None:
#         expires_delta = timedelta(
#             minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
#         )

#     expiration = datetime.now(timezone.utc) + expires_delta

#     payload = {
#         "sub": subject,
#         "exp": expiration,
#     }

#     return jwt.encode(
#         payload,
#         JWT_SECRET_KEY,
#         algorithm=JWT_ALGORITHM,
#     )


# async def get_current_user(
#     token: Annotated[str, Depends(oauth2_scheme)],
# ) -> User:

#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Invalid or expired access token.",
#         headers={"WWW-Authenticate": "Bearer"},
#     )

#     try:
#         payload = jwt.decode(
#             token,
#             JWT_SECRET_KEY,
#             algorithms=[JWT_ALGORITHM],
#         )

#         token_data = TokenPayload(**payload)

#         if token_data.sub is None:
#             raise credentials_exception

#     except InvalidTokenError as exc:
#         raise credentials_exception from exc

#     user = get_user(token_data.sub)

#     if user is None:
#         raise credentials_exception

#     if user.disabled:
#         raise HTTPException(
#             status_code=400,
#             detail="Inactive user",
#         )

#     return user


# @app.post("/login")
# async def login(
#     form_data: Annotated[
#         OAuth2PasswordRequestForm,
#         Depends(),
#     ],
# ):
#     user = authenticate_user(
#         form_data.username,
#         form_data.password,
#     )

#     if user is None:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Incorrect username or password",
#             headers={"WWW-Authenticate": "Bearer"},
#         )

#     access_token = create_access_token(user.username)

#     return {
#         "access_token": access_token,
#         "token_type": "bearer",
#     }


# @app.get("/profile")
# async def profile(
#     current_user: Annotated[
#         User,
#         Depends(get_current_user),
#     ],
# ):
#     return current_user