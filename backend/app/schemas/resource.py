from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ResourceCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=20, max_length=5000)
    category: str = Field(..., description="funding, mentorship, legal, accounting, prototyping, program, other")
    resource_type: str | None = Field(None, description="grant, loan, service, program, tool")
    stage_eligibility: list[str] | None = Field(default=None, max_length=10)
    location_eligibility: list[str] | None = Field(default=None, max_length=50)
    other_eligibility: str | None = Field(None, max_length=1000)
    amount_min: Decimal | None = Field(None, ge=0)
    amount_max: Decimal | None = Field(None, ge=0)
    currency: str = Field("USD", min_length=3, max_length=3)
    application_url: str | None = Field(None, max_length=500)
    deadline: date | None = None
    tags: list[str] | None = Field(default=None, max_length=20)

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        allowed = ["funding", "mentorship", "legal", "accounting", "prototyping", "program", "other"]
        if v not in allowed:
            raise ValueError(f"category must be one of {allowed}")
        return v


class ResourceUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=255)
    description: str | None = Field(None, min_length=20, max_length=5000)
    category: str | None = None
    resource_type: str | None = None
    stage_eligibility: list[str] | None = Field(default=None, max_length=10)
    location_eligibility: list[str] | None = Field(default=None, max_length=50)
    other_eligibility: str | None = Field(None, max_length=1000)
    amount_min: Decimal | None = Field(None, ge=0)
    amount_max: Decimal | None = Field(None, ge=0)
    application_url: str | None = Field(None, max_length=500)
    deadline: date | None = None
    tags: list[str] | None = Field(default=None, max_length=20)
    is_active: bool | None = None
    is_featured: bool | None = None


class ResourceResponse(BaseModel):
    id: UUID
    organization_id: UUID | None = None
    created_by: UUID | None = None
    title: str
    description: str
    category: str
    resource_type: str | None = None
    stage_eligibility: list | None = None
    location_eligibility: list | None = None
    other_eligibility: str | None = None
    amount_min: Decimal | None = None
    amount_max: Decimal | None = None
    currency: str
    application_url: str | None = None
    deadline: date | None = None
    tags: list | None = None
    is_featured: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
