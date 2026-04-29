from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class QuestionResponse(BaseModel):
    """Interview question response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    text: str
    category: Optional[str] = None
    difficulty: Optional[str] = None
    tips: Optional[str] = None
    created_at: Optional[datetime] = None


class QuestionListResponse(BaseModel):
    """Paginated question list response."""

    total: int
    page: int
    limit: int
    data: List[QuestionResponse]
