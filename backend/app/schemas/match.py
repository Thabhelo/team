from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.user import UserPublicResponse


class IntroRequest(BaseModel):
    message: str = Field(
        default="",
        max_length=500,
        description="Introduction message (max 500 characters).",
    )


class IntroResponse(BaseModel):
    accept: bool = Field(..., description="Whether to accept the introduction request")
    message: str | None = Field(None, max_length=500, description="Optional response message")


class MatchStatusUpdate(BaseModel):
    status: str = Field(..., description="New status: viewed, saved, dismissed")


class MatchResponse(BaseModel):
    id: UUID
    user_id: UUID
    target_user_id: UUID
    match_score: int
    match_explanation: str | None = None
    complementarity_score: int | None = None
    commitment_alignment_score: int | None = None
    location_fit_score: int | None = None
    intent_score: int | None = None
    interest_overlap_score: int | None = None
    preference_alignment_score: int | None = None
    status: str
    intro_requested_at: datetime | None = None
    intro_accepted_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    target_user: UserPublicResponse | None = None

    class Config:
        from_attributes = True


class MatchWithUserResponse(BaseModel):
    id: UUID
    user_id: UUID
    target_user_id: UUID
    match_score: int
    match_explanation: str | None = None
    complementarity_score: int | None = None
    commitment_alignment_score: int | None = None
    location_fit_score: int | None = None
    intent_score: int | None = None
    interest_overlap_score: int | None = None
    preference_alignment_score: int | None = None
    status: str
    intro_requested_at: datetime | None = None
    intro_accepted_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    target_user: UserPublicResponse

    class Config:
        from_attributes = True
