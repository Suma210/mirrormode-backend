from __future__ import annotations

import random
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.result import Result
from app.models.session import Session as InterviewSession


async def analyze_speech_stub(video_url: str) -> Dict[str, Any]:
    """Stub speech analysis."""
    _ = video_url
    score = round(random.uniform(65, 90), 2)
    transcript = (
        "In my previous role, I led a cross-functional effort to reduce API latency by 30%. "
        "I started by profiling the hottest endpoints, then introduced query optimizations and caching. "
        "We validated improvements with load tests and rolled out safely using feature flags."
    )
    filler_words = {
        "um": random.randint(0, 12),
        "like": random.randint(0, 10),
        "basically": random.randint(0, 6),
    }
    return {"score": score, "transcript": transcript, "filler_words": filler_words}


async def analyze_nonverbal_stub(video_url: str) -> Dict[str, Any]:
    """Stub nonverbal analysis."""
    _ = video_url
    score = round(random.uniform(60, 85), 2)
    posture_score = round(random.uniform(60, 90), 2)
    timeline: List[Dict[str, Any]] = [{"t": t, "contact": bool(random.getrandbits(1))} for t in [0, 15, 30, 45, 60]]
    return {"score": score, "timeline": timeline, "posture_score": posture_score}


async def analyze_content_stub(video_url: str, transcript: str) -> Dict[str, Any]:
    """Stub content analysis."""
    _ = video_url
    _ = transcript
    score = round(random.uniform(70, 88), 2)
    feedback = {
        "strengths": [
            "Clear structure with a concise setup and outcome.",
            "Good use of measurable impact and ownership.",
            "Demonstrates collaboration and validation via testing.",
        ],
        "improvements": [
            "Add more context on constraints and trade-offs.",
            "Highlight decision points and alternatives considered.",
            "End with lessons learned and what you would do differently next time.",
        ],
    }
    keywords_used = ["profiling", "latency", "caching", "load testing", "feature flags"]
    return {"score": score, "feedback": feedback, "keywords_used": keywords_used}


async def run_ai_pipeline(session_id: str, db: Session) -> None:
    """
    Main orchestrator for interview analysis.
    """
    session: Optional[InterviewSession] = None
    try:
        sid = uuid.UUID(session_id)
        session = db.query(InterviewSession).filter(InterviewSession.id == sid).first()
        if not session:
            return

        session.status = "processing"
        db.add(session)
        db.commit()

        if not session.video_url:
            raise ValueError("Missing video_url")

        speech = await analyze_speech_stub(session.video_url)
        nonverbal = await analyze_nonverbal_stub(session.video_url)
        content = await analyze_content_stub(session.video_url, speech["transcript"])

        overall_score = round(
            float(speech["score"]) * 0.3 + float(nonverbal["score"]) * 0.3 + float(content["score"]) * 0.4,
            2,
        )

        result = Result(
            session_id=session.id,
            content_score=float(content["score"]),
            nonverbal_score=float(nonverbal["score"]),
            speech_score=float(speech["score"]),
            overall_score=overall_score,
            filler_words=speech["filler_words"],
            eye_contact_timeline=nonverbal["timeline"],
            transcript=speech["transcript"],
            feedback=content["feedback"],
        )
        db.add(result)
        db.commit()

        session.status = "completed"
        db.add(session)
        db.commit()
    except Exception as e:
        if session is not None:
            session.status = "failed"
            db.add(session)
            db.commit()
        print(f"AI pipeline failed for session {session_id}: {e}")


async def get_pipeline_status_impl(session_id: str, db: Session) -> str:
    """Get the current pipeline status for a session."""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        return "unknown"
    session = db.query(InterviewSession).filter(InterviewSession.id == sid).first()
    return session.status if session else "unknown"


# Public API name expected by routers/spec.
async def get_pipeline_status(session_id: str, db: Session) -> str:
    """Return the current status for a session."""
    return await get_pipeline_status_impl(session_id, db)



