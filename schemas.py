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

class UploadUrlRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=1, max_length=255)
    size: int = Field(gt=0, le=10 * 1024 * 1024)

class UploadUrlResponse(BaseModel):
    file_id: int
    upload_url: str
    expires_in: int