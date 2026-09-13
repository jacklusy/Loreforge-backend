"""Request/response schemas for the current user's own profile."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserRead(BaseModel):
    """The current user's own account info."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class ChangePasswordRequest(BaseModel):
    """Payload to change the current user's password."""

    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)
