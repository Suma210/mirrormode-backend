from __future__ import annotations

import uuid
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.models.question import Question
from app.models.result import Result
from app.models.session import Session as InterviewSession
from app.schemas.session import ResultResponse, SessionResponse, StartSessionRequest, UploadVideoResponse
from app.services.ai_pipeline import get_pipeline_status, run_ai_pipeline
from app.utils.deps import get_current_user, get_session_or_404
from app.utils.upload import upload_video_to_cloudinary, validate_video

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


def _to_session_response(s: InterviewSession) -> SessionResponse:
    return SessionResponse(
        id=str(s.id),
        user_id=str(s.user_id),
        question_id=str(s.question_id) if s.question_id else None,
        status=s.status,
        video_url=s.video_url,
        duration_secs=s.duration_secs,
        created_at=s.created_at,
    )


def _to_result_response(r: Result) -> ResultResponse:
    return ResultResponse(
        id=str(r.id),
        session_id=str(r.session_id),
        content_score=r.content_score,
        nonverbal_score=r.nonverbal_score,
        speech_score=r.speech_score,
        overall_score=r.overall_score,
        filler_words=r.filler_words,
        eye_contact_timeline=r.eye_contact_timeline,
        transcript=r.transcript,
        feedback=r.feedback,
        created_at=r.created_at,
    )


async def _run_pipeline_background(session_id: str) -> None:
    db = SessionLocal()
    try:
        await run_ai_pipeline(session_id, db)
    finally:
        db.close()


@router.post("/start", response_model=SessionResponse, status_code=201)
async def start_session(
    body: StartSessionRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Create a new session with status='pending'."""
    try:
        qid = uuid.UUID(body.question_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid question_id")

    question = db.query(Question).filter(Question.id == qid).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    s = InterviewSession(user_id=current_user.id, question_id=question.id, status="pending")
    db.add(s)
    db.commit()
    db.refresh(s)
    return _to_session_response(s)


@router.post("/upload-video", response_model=UploadVideoResponse, status_code=200)
async def upload_video(
    background_tasks: BackgroundTasks,
    session_id: str = Query(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Upload a session video, set status='processing', and enqueue AI analysis."""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session_id")

    session: Optional[InterviewSession] = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == sid, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status != "pending":
        raise HTTPException(status_code=400, detail="Session is not in pending state")

    await validate_video(file)
    video_url = await upload_video_to_cloudinary(file)

    session.video_url = video_url
    session.status = "processing"
    db.add(session)
    db.commit()
    db.refresh(session)

    background_tasks.add_task(_run_pipeline_background, str(session.id))

    return {
        "session_id": str(session.id),
        "status": session.status,
        "video_url": session.video_url,
        "message": "Video uploaded successfully. Processing started.",
    }


@router.get("", response_model=List[SessionResponse])
async def list_sessions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """List all sessions for the current user (newest first)."""
    rows = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
    return [_to_session_response(s) for s in rows]


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session: InterviewSession = Depends(get_session_or_404)):
    """Get a single session (must belong to current user)."""
    return _to_session_response(session)


@router.get("/{session_id}/result", response_model=ResultResponse)
async def get_result(
    session: InterviewSession = Depends(get_session_or_404),
    db: Session = Depends(get_db),
):
    """Get a session result, or 404 if not ready."""
    result = db.query(Result).filter(Result.session_id == session.id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Result not ready yet")
    return _to_result_response(result)


@router.get("/{session_id}/status", status_code=200)
async def session_status(
    session_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Return a quick status check for the session."""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session_id")

    session: Optional[InterviewSession] = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == sid, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    status = await get_pipeline_status(str(session.id), db)
    message = (
        "Pending"
        if status == "pending"
        else "Processing in progress"
        if status == "processing"
        else "Completed"
        if status == "completed"
        else "Failed"
        if status == "failed"
        else "Unknown"
    )
    return {"session_id": str(session.id), "status": status, "message": message}


@router.delete("/{session_id}", status_code=204)
async def delete_session(
    session: InterviewSession = Depends(get_session_or_404),
    db: Session = Depends(get_db),
):
    """Delete a session and its result (must belong to current user)."""
    db.query(Result).filter(Result.session_id == session.id).delete(synchronize_session=False)
    db.delete(session)
    db.commit()
    return None
