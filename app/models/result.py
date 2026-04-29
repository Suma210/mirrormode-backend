import uuid
from sqlalchemy import Column, Float, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.database import Base

class Result(Base):
    __tablename__ = "results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False)
    content_score = Column(Float)
    nonverbal_score = Column(Float)
    speech_score = Column(Float)
    overall_score = Column(Float)
    filler_words = Column(JSONB)
    eye_contact_timeline = Column(JSONB)
    transcript = Column(Text)
    feedback = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())