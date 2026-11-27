
from pydantic import BaseModel


class LoginRequest(BaseModel):
    """Schema for receiving user login credentials."""

    username: str
    password: str


class TokenResponse(BaseModel):
    """Schema for returning JWT authentication details."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
