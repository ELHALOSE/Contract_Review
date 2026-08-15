from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    id: int
    is_active: bool
    role: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }

class Token(BaseModel):
    access_token: str
    token_type: str

class UpdateUser(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: str
    is_active: bool


class ContractCreate(BaseModel):
    s3_path: str
    contract_name: str


class ContractResponse(BaseModel):
    id: int
    user_id: int
    contract_name: str
    s3_path: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }