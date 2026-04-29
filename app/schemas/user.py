from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class UserResponse(BaseModel):
    """Public user profile response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: EmailStr
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None


class UpdateProfileRequest(BaseModel):
    """Profile update payload. Use exclude_unset=True when applying."""

    name: Optional[str] = None
    avatar_url: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    """Change password payload."""

    old_password: str
    new_password: str


class UserStatsResponse(BaseModel):
    """Basic user statistics response."""

    total_sessions: int
    completed_sessions: int
    average_score: Optional[float] = None
    best_score: Optional[float] = None
