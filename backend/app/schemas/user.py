import re
from datetime import date, datetime
from urllib.parse import urlparse
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.constants.enums import (
    AREAS_OF_OWNERSHIP,
    GENDERS,
    IDEA_STATUSES,
    IMPORTANCE_LEVELS,
    PROFILE_STATUSES,
    READY_TO_START_OPTIONS,
)


class SkillItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    level: str = Field(..., description="Skill level: beginner, intermediate, advanced, expert")
    years: int = Field(..., ge=0, le=50)


class ProofOfWork(BaseModel):
    type: str = Field(..., description="Type: github, portfolio, project, publication, etc.")
    url: str = Field(..., description="URL to the proof of work")
    description: str | None = Field(None, max_length=500)


def _normalize_int(v):
    """Normalize integer inputs: '02' -> 2, '' -> None."""
    if v is None or v == "":
        return None
    if isinstance(v, str):
        v = v.strip()
        if not v:
            return None
        return int(v)
    return v


def _validate_one_of_required(value: str, allowed: list[str], field_name: str) -> str:
    """Validate that value is in allowed list (for required fields)."""
    if value not in allowed:
        raise ValueError(f"{field_name} must be one of {allowed}")
    return value


def _validate_one_of_optional(value: str | None, allowed: list[str], field_name: str) -> str | None:
    """Validate that value is in allowed list or None (for optional fields)."""
    if value is None:
        return value
    if value not in allowed:
        raise ValueError(f"{field_name} must be one of {allowed}")
    return value


def _validate_list_items(value: list[str], allowed: list[str], field_name: str) -> list[str]:
    """Validate that each item in value is in allowed list."""
    for item in value:
        if item not in allowed:
            raise ValueError(f"Invalid {field_name}: {item}. Must be one of {allowed}")
    return value


def _validate_url_format(url: str) -> bool:
    """Validate basic URL format and structure."""
    if not url:
        return False

    try:
        result = urlparse(url)
        # Must have scheme and netloc (domain)
        return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
    except (ValueError, TypeError):
        return False


def _validate_linkedin_url(url: str) -> str:
    """Validate LinkedIn URL format and domain."""
    if not url:
        raise ValueError("LinkedIn URL is required")

    if not _validate_url_format(url):
        raise ValueError("Please enter a valid LinkedIn URL")

    # Check domain
    parsed = urlparse(url.lower())
    if 'linkedin.com' not in parsed.netloc:
        raise ValueError("LinkedIn URL must be from linkedin.com domain")

    # Check for reasonable path pattern (optional but helpful)
    if parsed.path and not re.match(r'^/(in|pub|company)/', parsed.path):
        # Allow it but could add warning in future
        pass

    return url


def _validate_optional_url(url: str | None, field_name: str) -> str | None:
    """Validate optional URL fields - must be valid format when provided."""
    if not url or url.strip() == "":
        return None

    url = url.strip()
    if not _validate_url_format(url):
        raise ValueError(f"Please enter a valid {field_name}")

    return url


def _validate_domain_specific_url(url: str | None, domain: str, field_name: str) -> str | None:
    """Validate URL for specific domain (e.g., GitHub, Twitter)."""
    if not url or url.strip() == "":
        return None

    url = url.strip()
    if not _validate_url_format(url):
        raise ValueError(f"Please enter a valid {field_name}")

    parsed = urlparse(url.lower())
    if domain not in parsed.netloc:
        raise ValueError(f"{field_name} must be from {domain}")

    return url


class UserOnboarding(BaseModel):
    """Full onboarding payload. Email/name optional (from Clerk token)."""

    email: str | None = None
    name: str | None = None
    avatar_url: str | None = None

    # Required
    linkedin_url: str = Field(..., max_length=500)
    location: str = Field(..., max_length=500)
    introduction: str = Field(..., max_length=2000)
    is_technical: bool = Field(...)
    idea_status: str = Field(..., description="not_set_on_idea | have_ideas_flexible | building_specific_idea")
    ready_to_start: str = Field(..., description="now | 1_month | 3_months | 6_months | exploring")
    areas_of_ownership: list[str] = Field(..., min_length=1)
    topics_of_interest: list[str] = Field(..., min_length=1)
    equity_expectation: str = Field(..., max_length=500)
    looking_for_description: str = Field(..., max_length=1000)

    # Optional basics
    gender: str | None = Field(None, max_length=20)
    birthdate: date | None = None
    location_city: str | None = Field(None, max_length=100)
    location_state: str | None = Field(None, max_length=100)
    location_country: str | None = Field(None, max_length=100)
    location_latitude: float | None = None
    location_longitude: float | None = None
    twitter_url: str | None = Field(None, max_length=500)
    instagram_url: str | None = Field(None, max_length=500)
    calendly_url: str | None = Field(None, max_length=500)
    video_intro_url: str | None = Field(None, max_length=500)
    life_story: str | None = Field(None, max_length=2000)
    hobbies: str | None = Field(None, max_length=1000)
    impressive_accomplishment: str | None = Field(None, max_length=2000)
    education_history: str | None = Field(None, max_length=2000)
    employment_history: str | None = Field(None, max_length=2000)
    experience_years: int | None = Field(None, ge=0, le=70)
    previous_startups: int = Field(0, ge=0, le=50)
    github_url: str | None = Field(None, max_length=500)
    portfolio_url: str | None = Field(None, max_length=500)
    commitment: str | None = Field(None, max_length=50)
    work_location_preference: str | None = Field(None, max_length=50)

    # Optional startup (if building)
    startup_name: str | None = Field(None, max_length=255)
    startup_description: str | None = Field(None, max_length=2000)
    startup_progress: str | None = None
    startup_funding: str | None = None
    domain_expertise: list[str] | None = None

    # Preferences (optional)
    pref_idea_status: str | None = None
    pref_idea_importance: str | None = None
    pref_technical: bool | None = None
    pref_technical_importance: str | None = None
    pref_match_timing: bool | None = None
    pref_timing_importance: str | None = None
    pref_location_type: str | None = None
    pref_location_distance_miles: int | None = Field(None, ge=1, le=5000)
    pref_location_importance: str | None = None
    pref_age_min: int | None = Field(None, ge=18, le=100)
    pref_age_max: int | None = Field(None, ge=18, le=100)
    pref_age_importance: str | None = None
    pref_cofounder_areas: list[str] | None = None
    pref_areas_importance: str | None = None
    pref_shared_interests: bool | None = None
    pref_interests_importance: str | None = None
    alert_on_new_matches: bool = False

    @model_validator(mode="before")
    @classmethod
    def normalize_empty_fields(cls, data):
        if isinstance(data, dict):
            for field_name in ["email", "name"]:
                if field_name in data:
                    v = data[field_name]
                    if v == "" or v is None or (isinstance(v, str) and not v.strip()):
                        data.pop(field_name, None)
        return data

    @field_validator("idea_status")
    @classmethod
    def validate_idea_status(cls, v: str) -> str:
        return _validate_one_of_required(v, IDEA_STATUSES, "idea_status")

    @field_validator("ready_to_start")
    @classmethod
    def validate_ready_to_start(cls, v: str) -> str:
        return _validate_one_of_required(v, READY_TO_START_OPTIONS, "ready_to_start")

    @field_validator("areas_of_ownership")
    @classmethod
    def validate_areas(cls, v: list[str]) -> list[str]:
        return _validate_list_items(v, AREAS_OF_OWNERSHIP, "areas_of_ownership")

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, GENDERS, "gender")

    @field_validator(
        "pref_idea_importance",
        "pref_technical_importance",
        "pref_timing_importance",
        "pref_location_importance",
        "pref_age_importance",
        "pref_areas_importance",
        "pref_interests_importance",
    )
    @classmethod
    def validate_importance(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, IMPORTANCE_LEVELS, "importance")

    @field_validator(
        "experience_years",
        "pref_age_min",
        "pref_age_max",
        "pref_location_distance_miles",
        mode="before",
    )
    @classmethod
    def normalize_integers(cls, v):
        return _normalize_int(v) if v is not None and (isinstance(v, str) or v == "") else v

    @field_validator("previous_startups", mode="before")
    @classmethod
    def normalize_previous_startups(cls, v):
        n = _normalize_int(v) if (v is not None and (isinstance(v, str) or v == "")) else v
        return 0 if n is None else n

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(cls, v: str) -> str:
        return _validate_linkedin_url(v)

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "github.com", "GitHub URL")

    @field_validator("portfolio_url")
    @classmethod
    def validate_portfolio_url(cls, v: str | None) -> str | None:
        return _validate_optional_url(v, "Portfolio URL")

    @field_validator("calendly_url")
    @classmethod
    def validate_calendly_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "calendly.com", "Calendly URL")

    @field_validator("video_intro_url")
    @classmethod
    def validate_video_intro_url(cls, v: str | None) -> str | None:
        return _validate_optional_url(v, "Video intro URL")

    @field_validator("twitter_url")
    @classmethod
    def validate_twitter_url(cls, v: str | None) -> str | None:
        # Accept both twitter.com and x.com
        if not v or v.strip() == "":
            return None

        v = v.strip()
        if not _validate_url_format(v):
            raise ValueError("Please enter a valid Twitter/X URL")

        parsed = urlparse(v.lower())
        if not any(domain in parsed.netloc for domain in ['twitter.com', 'x.com']):
            raise ValueError("Twitter URL must be from twitter.com or x.com")

        return v

    @field_validator("instagram_url")
    @classmethod
    def validate_instagram_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "instagram.com", "Instagram URL")

    @model_validator(mode="after")
    def validate_age_range(self):
        if (
            self.pref_age_min is not None and self.pref_age_max is not None
            and self.pref_age_min > self.pref_age_max
        ):
            raise ValueError("pref_age_min must be <= pref_age_max")
        return self

    model_config = ConfigDict(populate_by_name=True)


class UserUpdate(BaseModel):
    """Partial update; all fields optional."""

    name: str | None = Field(None, min_length=2, max_length=255)
    avatar_url: str | None = Field(None, max_length=500)
    introduction: str | None = Field(None, max_length=2000)
    location: str | None = Field(None, max_length=500)
    location_city: str | None = Field(None, max_length=100)
    location_state: str | None = Field(None, max_length=100)
    location_country: str | None = Field(None, max_length=100)
    location_latitude: float | None = None
    location_longitude: float | None = None
    gender: str | None = Field(None, max_length=20)
    birthdate: date | None = None
    linkedin_url: str | None = Field(None, max_length=500)
    twitter_url: str | None = Field(None, max_length=500)
    instagram_url: str | None = Field(None, max_length=500)
    calendly_url: str | None = Field(None, max_length=500)
    video_intro_url: str | None = Field(None, max_length=500)
    github_url: str | None = Field(None, max_length=500)
    portfolio_url: str | None = Field(None, max_length=500)
    life_story: str | None = Field(None, max_length=2000)
    hobbies: str | None = Field(None, max_length=1000)
    impressive_accomplishment: str | None = Field(None, max_length=2000)
    education_history: str | None = Field(None, max_length=2000)
    employment_history: str | None = Field(None, max_length=2000)
    experience_years: int | None = Field(None, ge=0, le=70)
    previous_startups: int | None = Field(None, ge=0, le=50)
    idea_status: str | None = None
    is_technical: bool | None = None
    startup_name: str | None = Field(None, max_length=255)
    startup_description: str | None = Field(None, max_length=2000)
    startup_progress: str | None = None
    startup_funding: str | None = None
    ready_to_start: str | None = None
    commitment: str | None = None
    areas_of_ownership: list[str] | None = None
    topics_of_interest: list[str] | None = None
    domain_expertise: list[str] | None = None
    equity_expectation: str | None = Field(None, max_length=500)
    work_location_preference: str | None = None
    looking_for_description: str | None = Field(None, max_length=1000)
    pref_idea_status: str | None = None
    pref_idea_importance: str | None = None
    pref_technical: bool | None = None
    pref_technical_importance: str | None = None
    pref_match_timing: bool | None = None
    pref_timing_importance: str | None = None
    pref_location_type: str | None = None
    pref_location_distance_miles: int | None = Field(None, ge=1, le=5000)
    pref_location_importance: str | None = None
    pref_age_min: int | None = Field(None, ge=18, le=100)
    pref_age_max: int | None = Field(None, ge=18, le=100)
    pref_age_importance: str | None = None
    pref_cofounder_areas: list[str] | None = None
    pref_areas_importance: str | None = None
    pref_shared_interests: bool | None = None
    pref_interests_importance: str | None = None
    alert_on_new_matches: bool | None = None

    @field_validator("idea_status")
    @classmethod
    def validate_idea_status(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, IDEA_STATUSES, "idea_status")

    @field_validator("ready_to_start")
    @classmethod
    def validate_ready_to_start(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, READY_TO_START_OPTIONS, "ready_to_start")

    @field_validator("areas_of_ownership")
    @classmethod
    def validate_areas(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        return _validate_list_items(v, AREAS_OF_OWNERSHIP, "areas_of_ownership")

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, GENDERS, "gender")

    @field_validator(
        "pref_idea_importance",
        "pref_technical_importance",
        "pref_timing_importance",
        "pref_location_importance",
        "pref_age_importance",
        "pref_areas_importance",
        "pref_interests_importance",
    )
    @classmethod
    def validate_importance(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, IMPORTANCE_LEVELS, "importance")

    @field_validator(
        "experience_years",
        "pref_age_min",
        "pref_age_max",
        "pref_location_distance_miles",
        mode="before",
    )
    @classmethod
    def normalize_integers(cls, v):
        return _normalize_int(v) if (v is not None and (isinstance(v, str) or v == "")) else v

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(cls, v: str | None) -> str | None:
        if not v or v.strip() == "":
            return None

        v = v.strip()
        if not _validate_url_format(v):
            raise ValueError("Please enter a valid LinkedIn URL")

        parsed = urlparse(v.lower())
        if 'linkedin.com' not in parsed.netloc:
            raise ValueError("LinkedIn URL must be from linkedin.com domain")

        return v

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "github.com", "GitHub URL")

    @field_validator("portfolio_url")
    @classmethod
    def validate_portfolio_url(cls, v: str | None) -> str | None:
        return _validate_optional_url(v, "Portfolio URL")

    @field_validator("calendly_url")
    @classmethod
    def validate_calendly_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "calendly.com", "Calendly URL")

    @field_validator("video_intro_url")
    @classmethod
    def validate_video_intro_url(cls, v: str | None) -> str | None:
        return _validate_optional_url(v, "Video intro URL")

    @field_validator("twitter_url")
    @classmethod
    def validate_twitter_url(cls, v: str | None) -> str | None:
        # Accept both twitter.com and x.com
        if not v or v.strip() == "":
            return None

        v = v.strip()
        if not _validate_url_format(v):
            raise ValueError("Please enter a valid Twitter/X URL")

        parsed = urlparse(v.lower())
        if not any(domain in parsed.netloc for domain in ['twitter.com', 'x.com']):
            raise ValueError("Twitter URL must be from twitter.com or x.com")

        return v

    @field_validator("instagram_url")
    @classmethod
    def validate_instagram_url(cls, v: str | None) -> str | None:
        return _validate_domain_specific_url(v, "instagram.com", "Instagram URL")

    @model_validator(mode="after")
    def validate_age_range(self):
        if (
            self.pref_age_min is not None and self.pref_age_max is not None
            and self.pref_age_min > self.pref_age_max
        ):
            raise ValueError("pref_age_min must be <= pref_age_max")
        return self


class AdminUserUpdate(UserUpdate):
    """Admin-only: update any user field plus profile_status and is_active."""
    profile_status: str | None = Field(None, description="incomplete, pending_review, approved, rejected")
    is_active: bool | None = None

    @field_validator("profile_status")
    @classmethod
    def validate_profile_status(cls, v: str | None) -> str | None:
        return _validate_one_of_optional(v, PROFILE_STATUSES, "profile_status")


class UserResponse(BaseModel):
    """Full profile response for GET /users/me."""

    id: UUID
    email: str
    name: str
    avatar_url: str | None = None
    introduction: str | None = None
    location: str | None = None
    location_city: str | None = None
    location_state: str | None = None
    location_country: str | None = None
    location_latitude: float | None = None
    location_longitude: float | None = None
    gender: str | None = None
    birthdate: date | None = None
    linkedin_url: str | None = None
    twitter_url: str | None = None
    instagram_url: str | None = None
    calendly_url: str | None = None
    video_intro_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    life_story: str | None = None
    hobbies: str | None = None
    impressive_accomplishment: str | None = None
    education_history: str | None = None
    employment_history: str | None = None
    experience_years: int | None = None
    previous_startups: int | None = Field(default=0, ge=0, le=50)
    idea_status: str | None = None
    is_technical: bool | None = None
    startup_name: str | None = None
    startup_description: str | None = None
    startup_progress: str | None = None
    startup_funding: str | None = None
    ready_to_start: str | None = None
    commitment: str | None = None
    areas_of_ownership: list | None = None
    topics_of_interest: list | None = None
    domain_expertise: list | None = None
    equity_expectation: str | None = None
    work_location_preference: str | None = None
    looking_for_description: str | None = None
    pref_idea_status: str | None = None
    pref_idea_importance: str | None = None
    pref_technical: bool | None = None
    pref_technical_importance: str | None = None
    pref_match_timing: bool | None = None
    pref_timing_importance: str | None = None
    pref_location_type: str | None = None
    pref_location_distance_miles: int | None = None
    pref_location_importance: str | None = None
    pref_age_min: int | None = None
    pref_age_max: int | None = None
    pref_age_importance: str | None = None
    pref_cofounder_areas: list | None = None
    pref_areas_importance: str | None = None
    pref_shared_interests: bool | None = None
    pref_interests_importance: str | None = None
    alert_on_new_matches: bool = False
    behavior_agreement_accepted_at: datetime | None = None
    profile_status: str | None = None
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    is_banned: bool = False
    is_admin: bool = False

    @field_validator("previous_startups", mode="before")
    @classmethod
    def normalize_previous_startups(cls, v):
        return 0 if v is None else v

    @field_validator("alert_on_new_matches", mode="before")
    @classmethod
    def normalize_alert_on_new_matches(cls, v):
        return False if v is None else v

    model_config = ConfigDict(from_attributes=True)


class UserPublicResponse(BaseModel):
    """Public profile for GET /users/{id} and recommendations."""

    id: UUID
    name: str
    avatar_url: str | None = None
    introduction: str | None = None
    location: str | None = None
    location_city: str | None = None
    location_country: str | None = None
    idea_status: str | None = None
    is_technical: bool | None = None
    commitment: str | None = None
    areas_of_ownership: list | None = None
    topics_of_interest: list | None = None
    experience_years: int | None = None
    previous_startups: int | None = Field(default=0, ge=0, le=50)
    github_url: str | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None

    @field_validator("previous_startups", mode="before")
    @classmethod
    def normalize_previous_startups(cls, v):
        return 0 if v is None else v

    model_config = ConfigDict(from_attributes=True)


class ProfileDiscoverResponse(BaseModel):
    """Profile in discover/recommendations with optional 'matched before' tag."""
    profile: UserPublicResponse
    matched_before: bool = False


# ---------------------------------------------------------------------------
# Settings schemas
# ---------------------------------------------------------------------------

NOTIFICATION_FREQUENCIES = ["immediate", "daily", "weekly"]
INTRO_AUDIENCE = ["everyone", "verified_only"]
PROFILE_VISIBILITY_OPTIONS = ["public", "connections_only"]


class NotificationSettings(BaseModel):
    email_new_match: bool = True
    email_new_message: bool = True
    email_intro_request: bool = True
    email_profile_approved: bool = True
    email_weekly_digest: bool = False
    email_marketing: bool = False
    frequency: str = "immediate"

    @field_validator("frequency")
    @classmethod
    def validate_frequency(cls, v: str) -> str:
        return _validate_one_of_required(v, NOTIFICATION_FREQUENCIES, "frequency")


class PrivacySettings(BaseModel):
    profile_visibility: str = "public"
    show_email_to_connections: bool = False
    show_location: bool = True
    show_proof_of_work: bool = True
    search_visible: bool = True

    @field_validator("profile_visibility")
    @classmethod
    def validate_visibility(cls, v: str) -> str:
        return _validate_one_of_required(v, PROFILE_VISIBILITY_OPTIONS, "profile_visibility")


class CommunicationSettings(BaseModel):
    who_can_send_intros: str = "everyone"
    auto_accept_intros: bool = False

    @field_validator("who_can_send_intros")
    @classmethod
    def validate_intro_audience(cls, v: str) -> str:
        return _validate_one_of_required(v, INTRO_AUDIENCE, "who_can_send_intros")


class UserSettings(BaseModel):
    notifications: NotificationSettings = NotificationSettings()
    privacy: PrivacySettings = PrivacySettings()
    communication: CommunicationSettings = CommunicationSettings()


class UserSettingsUpdate(BaseModel):
    notifications: NotificationSettings | None = None
    privacy: PrivacySettings | None = None
    communication: CommunicationSettings | None = None


class UserSettingsResponse(BaseModel):
    settings: UserSettings

    model_config = ConfigDict(from_attributes=True)
