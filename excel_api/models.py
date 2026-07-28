from pydantic import BaseModel

class AddDataRequest(BaseModel):
    row: int
    column: int
    data: str

class AddDataRangeRequest(BaseModel):
    cell_range: str
    data: list[str]

class DeleteCellDataRequest(BaseModel):
    cell: str

class DeleteCellRangeRequest(BaseModel):
    cell_range: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    username: str
    disabled: bool = False


class UserInDatabase(User):
    hashed_password: str


class TokenPayload(BaseModel):
    sub: str | None = None