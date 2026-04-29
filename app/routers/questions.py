from __future__ import annotations

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.question import Question
from app.schemas.question import QuestionListResponse, QuestionResponse
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/questions", tags=["questions"])


def _to_question_response(q: Question) -> QuestionResponse:
    return QuestionResponse(
        id=str(q.id),
        text=q.text,
        category=q.category,
        difficulty=q.difficulty,
        tips=q.tips,
        created_at=q.created_at,
    )


@router.get("", response_model=QuestionListResponse)
async def list_questions(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List questions with optional filtering + pagination."""
    query = db.query(Question)
    if category:
        query = query.filter(Question.category == category)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)
    if search:
        query = query.filter(Question.text.ilike(f"%{search}%"))

    total = query.with_entities(func.count(Question.id)).scalar() or 0
    offset = (page - 1) * limit
    rows: List[Question] = (
        query.order_by(Question.created_at.desc()).offset(offset).limit(limit).all()
    )

    return {
        "total": int(total),
        "page": page,
        "limit": limit,
        "data": [_to_question_response(q) for q in rows],
    }


@router.post("/bookmark", status_code=200)
async def bookmark_question(
    question_id: str = Query(...),
    current_user=Depends(get_current_user),
):
    """Placeholder bookmark endpoint (bookmark table comes later)."""
    _ = current_user
    try:
        uuid.UUID(question_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid question_id")
    return {"success": True, "message": "Bookmarked (placeholder)"}


@router.get("/bookmarked", status_code=200)
async def list_bookmarked(current_user=Depends(get_current_user)):
    """Placeholder endpoint returning empty list for now."""
    _ = current_user
    return []


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(question_id: str, db: Session = Depends(get_db)):
    """Get a single question by UUID."""
    try:
        qid = uuid.UUID(question_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid question_id")

    q = db.query(Question).filter(Question.id == qid).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return _to_question_response(q)
