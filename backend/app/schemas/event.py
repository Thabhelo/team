from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class EventCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=20, max_length=5000)
    event_type: str | None = Field(None, description="workshop, networking, pitch, conference, webinar, other")
    start_datetime: datetime
    end_datetime: datetime | None = None
    timezone: str = Field("America/Chicago", max_length=50)
    location_type: str | None = Field(None, description="in_person, virtual, hybrid")
    location_address: str | None = Field(None, max_length=500)
    location_url: str | None = Field(None, max_length=500)
    registration_url: str | None = Field(None, max_length=500)
    registration_required: bool = False
    max_attendees: int | None = Field(default=None, ge=1, le=100000)
    tags: list[str] | None = Field(default=None, max_length=20)

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = ["workshop", "networking", "pitch", "conference", "webinar", "other"]
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v

    @field_validator("location_type")
    @classmethod
    def validate_location_type(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = ["in_person", "virtual", "hybrid"]
        if v not in allowed:
            raise ValueError(f"location_type must be one of {allowed}")
        return v


class EventUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=255)
    description: str | None = Field(None, min_length=20, max_length=5000)
    event_type: str | None = None
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    timezone: str | None = Field(None, max_length=50)
    location_type: str | None = None
    location_address: str | None = Field(None, max_length=500)
    location_url: str | None = Field(None, max_length=500)
    registration_url: str | None = Field(None, max_length=500)
    registration_required: bool | None = None
    max_attendees: int | None = Field(default=None, ge=1, le=100000)
    tags: list[str] | None = Field(default=None, max_length=20)
    is_active: bool | None = None
    is_featured: bool | None = None


class EventRSVP(BaseModel):
    rsvp_status: str = Field(..., description="going, maybe, not_going")

    @field_validator("rsvp_status")
    @classmethod
    def validate_rsvp_status(cls, v: str) -> str:
        allowed = ["going", "maybe", "not_going"]
        if v not in allowed:
            raise ValueError(f"rsvp_status must be one of {allowed}")
        return v


class EventResponse(BaseModel):
    id: UUID
    organization_id: UUID | None = None
    created_by: UUID | None = None
    title: str
    description: str
    event_type: str | None = None
    start_datetime: datetime
    end_datetime: datetime | None = None
    timezone: str
    location_type: str | None = None
    location_address: str | None = None
    location_url: str | None = None
    registration_url: str | None = None
    registration_required: bool
    max_attendees: int | None = None
    current_attendees: int
    tags: list | None = None
    is_featured: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
