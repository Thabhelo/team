from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    slug: str = Field(..., min_length=2, max_length=255, pattern=r"^[a-z0-9-]+$")
    description: str | None = Field(None, max_length=5000)
    website_url: str | None = Field(None, max_length=500)
    logo_url: str | None = Field(None, max_length=500)
    org_type: str | None = Field(None, description="accelerator, university, nonprofit, coworking, government, other")
    focus_areas: list[str] | None = Field(default=None, max_length=20)
    location: str | None = Field(None, max_length=255)
    contact_email: str | None = Field(None, max_length=255)
    contact_phone: str | None = Field(None, max_length=50)

    @field_validator("org_type")
    @classmethod
    def validate_org_type(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = ["accelerator", "university", "nonprofit", "coworking", "government", "other"]
        if v not in allowed:
            raise ValueError(f"org_type must be one of {allowed}")
        return v


class AdminOrganizationCreate(BaseModel):
    """Admin org creation: slug is auto-generated from name."""
    name: str = Field(..., min_length=2, max_length=255)
    description: str | None = Field(None, max_length=5000)
    website_url: str | None = Field(None, max_length=500)
    logo_url: str | None = Field(None, max_length=500)
    org_type: str | None = Field(None, description="accelerator, university, nonprofit, coworking, government, other")
    focus_areas: list[str] | None = Field(default=None, max_length=20)
    location: str | None = Field(None, max_length=255)
    contact_email: str | None = Field(None, max_length=255)
    contact_phone: str | None = Field(None, max_length=50)

    @field_validator("org_type")
    @classmethod
    def validate_org_type(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = ["accelerator", "university", "nonprofit", "coworking", "government", "other"]
        if v not in allowed:
            raise ValueError(f"org_type must be one of {allowed}")
        return v


class OrganizationUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=255)
    description: str | None = Field(None, max_length=5000)
    website_url: str | None = Field(None, max_length=500)
    logo_url: str | None = Field(None, max_length=500)
    org_type: str | None = None
    focus_areas: list[str] | None = Field(default=None, max_length=20)
    location: str | None = Field(None, max_length=255)
    contact_email: str | None = Field(None, max_length=255)
    contact_phone: str | None = Field(None, max_length=50)


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None = None
    website_url: str | None = None
    logo_url: str | None = None
    org_type: str | None = None
    focus_areas: list | None = None
    location: str | None = None
    is_verified: bool
    verification_method: str | None = None
    verified_at: datetime | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        from_attributes = True
