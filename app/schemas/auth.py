"""Request/response schemas for authentication endpoints."""
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Credentials submitted to the login endpoint."""

    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    """A successful login response."""

    access_token: str
    token_type: str = "bearer"
