from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from enums import FileStatus

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

class UserOut(BaseModel):
    id: int
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class FileOut(BaseModel):
    id: int
    filename: str
    size: int
    content_type: str
    status: FileStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)