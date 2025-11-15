import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, validator


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="Password must be 8-72 characters",
    )

    @validator("password")
    def validate_password_strength(cls, v):
        if len(v) < 8 or len(v) > 72:
            raise ValueError("Password must be 8-72 characters long")

        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")

        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("Password must contain at least one special character")

        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., max_length=72)


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    success: bool
    message: str
    data: dict
    meta: Optional[dict] = None


class Token(BaseModel):
    success: bool
    message: str
    data: dict


class TokenData(BaseModel):
    email: Optional[str] = None
