import uuid

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from sqlalchemy.sql import func

from app.database import Base


class Match(Base):
    __tablename__ = "matches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Match Score and Details
    match_score = Column(Integer, nullable=False, index=True)
    match_explanation = Column(Text, nullable=True)

    # Score Breakdown (for transparency)
    complementarity_score = Column(Integer, nullable=True)
    commitment_alignment_score = Column(Integer, nullable=True)
    location_fit_score = Column(Integer, nullable=True)
    intent_score = Column(Integer, nullable=True)
    interest_overlap_score = Column(Integer, nullable=True)
    preference_alignment_score = Column(Integer, nullable=True)

    # Status
    status = Column(String(50), default="pending", nullable=False, index=True)
    intro_requested_at = Column(TIMESTAMP, nullable=True)
    intro_accepted_at = Column(TIMESTAMP, nullable=True)

    # Metadata
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<Match {self.user_id} -> {self.target_user_id} score={self.match_score}>"
