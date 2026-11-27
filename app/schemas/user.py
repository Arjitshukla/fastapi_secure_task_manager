
from typing import Literal

from pydantic import BaseModel, Field, EmailStr


class UserCreate(BaseModel):
    """Schema for receiving new user registration data."""

    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)
    
    # Only user and admin roles are permitted.
    role: Literal["user", "admin"] = "user"


class UserResponse(BaseModel):
    """Schema for returning safe user information."""

    id: int
    username: str
    email: EmailStr
    role: Literal["user", "admin"]
