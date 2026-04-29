from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.result import Result
from app.models.session import Session as InterviewSession
from app.schemas.user import (
    ChangePasswordRequest,
    UpdateProfileRequest,
    UserResponse,
    UserStatsResponse,
)
from app.utils.deps import get_current_user
from app.utils.security import hash_password, verify_password

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user=Depends(get_current_user)):
    """Return the current user's profile."""
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "email": current_user.email,
        "avatar_url": current_user.avatar_url,
        "created_at": current_user.created_at,
    }


@router.put("/profile", response_model=UserResponse, status_code=200)
async def update_profile(
    body: UpdateProfileRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Update name and/or avatar_url for the current user (exclude_unset=True)."""
    updates = body.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(current_user, k, v)
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "email": current_user.email,
        "avatar_url": current_user.avatar_url,
        "created_at": current_user.created_at,
    }


@router.put("/change-password", status_code=200)
async def change_password(
    body: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Verify old password and update to a new password."""
    if not verify_password(body.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")
    current_user.password = hash_password(body.new_password)
    db.add(current_user)
    db.commit()
    return {"message": "Password updated successfully"}


@router.delete("/account", status_code=204)
async def delete_account(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Delete the user account and all related sessions/results."""
    session_ids = [
        row[0]
        for row in db.query(InterviewSession.id)
        .filter(InterviewSession.user_id == current_user.id)
        .all()
    ]
    if session_ids:
        db.query(Result).filter(Result.session_id.in_(session_ids)).delete(
            synchronize_session=False
        )
        db.query(InterviewSession).filter(InterviewSession.id.in_(session_ids)).delete(
            synchronize_session=False
        )

    db.delete(current_user)
    db.commit()
    return Response(status_code=204)


@router.get("/stats", response_model=UserStatsResponse)
async def get_stats(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Return session counts and score aggregates for the current user."""
    total_sessions = (
        db.query(func.count(InterviewSession.id))
        .filter(InterviewSession.user_id == current_user.id)
        .scalar()
        or 0
    )
    completed_sessions = (
        db.query(func.count(InterviewSession.id))
        .filter(
            InterviewSession.user_id == current_user.id,
            InterviewSession.status == "completed",
        )
        .scalar()
        or 0
    )

    avg_score, best_score = (
        db.query(func.avg(Result.overall_score), func.max(Result.overall_score))
        .join(InterviewSession, InterviewSession.id == Result.session_id)
        .filter(InterviewSession.user_id == current_user.id)
        .first()
        or (None, None)
    )

    return {
        "total_sessions": int(total_sessions),
        "completed_sessions": int(completed_sessions),
        "average_score": float(avg_score) if avg_score is not None else None,
        "best_score": float(best_score) if best_score is not None else None,
    }
