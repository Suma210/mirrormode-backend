from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class StartSessionRequest(BaseModel):
    """Start session payload."""

    question_id: str


class SessionResponse(BaseModel):
    """Interview session response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    question_id: Optional[str] = None
    status: Optional[str] = None
    video_url: Optional[str] = None
    duration_secs: Optional[int] = None
    created_at: Optional[datetime] = None


class ResultResponse(BaseModel):
    """Analysis result response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    content_score: Optional[float] = None
    nonverbal_score: Optional[float] = None
    speech_score: Optional[float] = None
    overall_score: Optional[float] = None
    filler_words: Optional[Dict[str, Any]] = None
    eye_contact_timeline: Optional[List[Dict[str, Any]]] = None
    transcript: Optional[str] = None
    feedback: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None


class SessionWithResultResponse(BaseModel):
    """Session plus its result (if available)."""

    session: SessionResponse
    result: Optional[ResultResponse] = None


class UploadVideoResponse(BaseModel):
    """Video upload response."""

    session_id: str
    status: str
    video_url: Optional[str] = None
    message: str
