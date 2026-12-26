"""
Pydantic schemas for admin endpoints.
Defines request/response models for the admin review queue system.
"""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, validator

from app.models.vetting import ReviewReason, ReviewStatus


class ReviewActionType(str, Enum):
    """Valid admin actions on review items."""
    APPROVE = "approve"
    REJECT = "reject"
    ESCALATE = "escalate"
    BAN = "ban"
    SUSPEND = "suspend"
    REQUIRE_REVERIFICATION = "require_reverification"
    RECALCULATE_METRICS = "recalculate_metrics"


class ReviewActionRequest(BaseModel):
    """Request model for taking action on a review item."""
    action: ReviewActionType
    admin_notes: str | None = Field(None, max_length=1000)
    decision_reason: str | None = Field(None, max_length=500)
    notify_user: bool = Field(default=False, description="Send notification to user")

    @validator('admin_notes')
    def validate_admin_notes(cls, v, values):
        if values.get('action') in [ReviewActionType.REJECT, ReviewActionType.BAN] and not v:
            raise ValueError('Admin notes required for rejection or ban actions')
        return v


class ReviewActionResponse(BaseModel):
    """Response model for review actions."""
    success: bool
    actions_taken: list[str]
    message: str
    review_status: str | None = None
    user_status: dict[str, Any] | None = None


class BulkReviewActionRequest(BaseModel):
    """Request model for bulk actions on review items."""
    review_ids: list[str] = Field(..., max_items=50, min_items=1)
    action: ReviewActionType
    admin_notes: str | None = Field(None, max_length=1000)
    decision_reason: str | None = Field(None, max_length=500)
    notify_user: bool = Field(default=False)


class BulkReviewActionResponse(BaseModel):
    """Response model for bulk review actions."""
    processed_count: int
    success_count: int
    error_count: int
    results: list[dict[str, Any]]
    message: str


class UserVerificationSummary(BaseModel):
    """Summary of user verification status."""
    id: str
    type: str
    status: str
    verified_at: datetime | None = None
    failure_reason: str | None = None


class UserReportSummary(BaseModel):
    """Summary of user report."""
    id: str
    reporter_name: str
    reason: str
    description: str | None = None
    created_at: datetime
    status: str


class AdminReviewQueueResponse(BaseModel):
    """Detailed response model for review queue items."""
    id: UUID
    user_id: UUID
    user_name: str
    user_email: str
    reason: str
    status: str
    priority: int
    description: str | None = None
    admin_notes: str | None = None
    decision_reason: str | None = None
    actions_taken: list[str] | None = None
    user_context: dict[str, Any] | None = None

    # Assignment info
    assigned_admin_id: UUID | None = None
    assigned_admin_name: str | None = None
    assigned_at: datetime | None = None

    # Resolution info
    resolved_at: datetime | None = None
    resolution_notes: str | None = None

    # Escalation info
    escalated_at: datetime | None = None
    escalation_reason: str | None = None

    # Timestamps
    created_at: datetime
    updated_at: datetime

    # Additional enrichment data
    user_quality_summary: dict[str, Any] | None = None
    user_verifications: list[dict[str, Any]] | None = None
    user_reports: list[dict[str, Any]] | None = None

    class Config:
        from_attributes = True


class AdminReviewQueueListResponse(BaseModel):
    """Paginated list response for review queue."""
    items: list[AdminReviewQueueResponse]
    total_count: int
    page_size: int
    current_page: int
    total_pages: int


class AdminDashboardStats(BaseModel):
    """Admin dashboard statistics."""
    queue_stats: dict[str, int] = Field(..., description="Queue statistics")
    reason_breakdown: dict[str, int] = Field(..., description="Breakdown by reason")
    activity_stats: dict[str, int | float] = Field(..., description="Activity statistics")
    system_health: dict[str, int] = Field(..., description="System health indicators")
    generated_at: datetime


class AdminUserSummary(BaseModel):
    """Summary of user for admin purposes."""
    id: UUID
    name: str
    email: str
    is_active: bool
    is_banned: bool
    profile_completeness: int
    trust_score: int
    report_count: int
    verification_badges: dict[str, bool]
    account_age_days: int
    created_at: datetime
    updated_at: datetime


class AdminReviewItemCreate(BaseModel):
    """Request model for creating review items."""
    user_id: UUID
    reason: ReviewReason
    priority: int = Field(default=3, ge=1, le=5)
    description: str | None = Field(None, max_length=1000)
    user_context: dict[str, Any] | None = None


class AdminReviewItemUpdate(BaseModel):
    """Request model for updating review items."""
    status: ReviewStatus | None = None
    priority: int | None = Field(None, ge=1, le=5)
    admin_notes: str | None = Field(None, max_length=1000)
    escalation_reason: str | None = Field(None, max_length=500)


class AdminActionAuditEntry(BaseModel):
    """Admin action audit entry."""
    id: UUID
    admin_id: UUID
    admin_name: str
    action: str
    target_type: str
    target_id: str
    details: dict[str, Any] | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class AdminStatsFilter(BaseModel):
    """Filter parameters for admin statistics."""
    start_date: datetime | None = None
    end_date: datetime | None = None
    admin_id: UUID | None = None
    action_type: str | None = None


class UserModerationHistory(BaseModel):
    """User's complete moderation history."""
    user_id: UUID
    review_items: list[AdminReviewQueueResponse]
    admin_actions: list[AdminActionAuditEntry]
    reports_received: list[UserReportSummary]
    ban_history: list[dict[str, Any]]
    suspension_history: list[dict[str, Any]]
    trust_score_history: list[dict[str, Any]]


class AdminNotificationSettings(BaseModel):
    """Admin notification preferences."""
    email_on_high_priority: bool = True
    email_on_escalation: bool = True
    email_on_assignment: bool = False
    daily_summary: bool = True
    notification_types: list[str] = []


class QueueMetrics(BaseModel):
    """Queue performance metrics."""
    avg_resolution_time_hours: float
    median_resolution_time_hours: float
    total_resolved_today: int
    total_resolved_week: int
    resolution_rate_percentage: float
    escalation_rate_percentage: float
    backlog_age_distribution: dict[str, int]  # "0-24h", "1-3d", "3-7d", "7d+"


class AdminPerformanceStats(BaseModel):
    """Individual admin performance statistics."""
    admin_id: UUID
    admin_name: str
    items_resolved: int
    avg_resolution_time_hours: float
    escalation_rate: float
    user_satisfaction_score: float | None = None
    specialization_areas: list[str]  # Most common review reasons handled
    active_period: dict[str, datetime]  # start/end dates


class SystemHealthMetrics(BaseModel):
    """Overall system health indicators."""
    queue_health: dict[str, Any]
    user_quality_trends: dict[str, Any]
    moderation_effectiveness: dict[str, Any]
    false_positive_rate: float
    user_appeal_success_rate: float
    automated_vs_manual_actions: dict[str, int]


class AdminReviewFilters(BaseModel):
    """Advanced filtering options for review queue."""
    status: list[ReviewStatus] | None = None
    reason: list[ReviewReason] | None = None
    priority_min: int | None = Field(None, ge=1, le=5)
    priority_max: int | None = Field(None, ge=1, le=5)
    assigned_admin_id: UUID | None = None
    created_after: datetime | None = None
    created_before: datetime | None = None
    user_trust_score_min: int | None = Field(None, ge=0, le=100)
    user_trust_score_max: int | None = Field(None, ge=0, le=100)
    user_report_count_min: int | None = Field(None, ge=0)
    has_verifications: bool | None = None
    keywords: str | None = Field(None, max_length=200)

    class Config:
        use_enum_values = True


class ReviewQueueExportRequest(BaseModel):
    """Request for exporting review queue data."""
    format: str = Field("csv", pattern="^(csv|json|xlsx)$")
    filters: AdminReviewFilters | None = None
    include_user_details: bool = False
    include_quality_metrics: bool = False
    date_range_days: int = Field(30, ge=1, le=365)


class AdminWebhookConfig(BaseModel):
    """Configuration for admin webhooks."""
    webhook_url: str = Field(..., pattern=r"^https?://.*")
    events: list[str]  # Which events to send
    secret_token: str | None = None
    enabled: bool = True
    retry_attempts: int = Field(3, ge=1, le=10)


class ReviewEscalationRule(BaseModel):
    """Automatic escalation rule configuration."""
    condition: dict[str, Any]  # JSON condition (e.g., {"reason": "multiple_reports", "age_hours": 24})
    action: str  # escalate, assign_to, increase_priority
    target_admin_id: UUID | None = None
    priority_change: int | None = Field(None, ge=-4, le=4)
    notification_message: str | None = None
    enabled: bool = True


class BulkUserAction(BaseModel):
    """Bulk action on multiple users."""
    user_ids: list[UUID] = Field(..., max_items=100)
    action: str = Field(..., pattern="^(ban|suspend|activate|recalculate_trust|require_reverification)$")
    reason: str = Field(..., max_length=500)
    notify_users: bool = False
    batch_size: int = Field(10, ge=1, le=50)


# Response models for specific endpoints

class QueueStatsResponse(BaseModel):
    """Response for queue statistics endpoint."""
    current_stats: AdminDashboardStats
    historical_trends: dict[str, list[dict[str, Any]]]
    comparative_metrics: dict[str, float]
    recommendations: list[str]


class AdminActivityResponse(BaseModel):
    """Response for admin activity tracking."""
    admin_id: UUID
    recent_actions: list[AdminActionAuditEntry]
    performance_metrics: AdminPerformanceStats
    workload_distribution: dict[str, int]
    time_distribution: dict[str, float]  # Hours spent on different activities


class UserRiskAssessment(BaseModel):
    """Risk assessment for a specific user."""
    user_id: UUID
    risk_level: str = Field(..., pattern="^(low|medium|high|critical)$")
    risk_factors: list[dict[str, Any]]
    recommended_actions: list[str]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    assessment_date: datetime
    next_review_date: datetime | None = None


class PlatformHealthReport(BaseModel):
    """Comprehensive platform health report."""
    report_date: datetime
    overall_health_score: float = Field(..., ge=0.0, le=100.0)
    queue_metrics: QueueMetrics
    system_metrics: SystemHealthMetrics
    trend_analysis: dict[str, Any]
    recommendations: list[dict[str, Any]]
    alerts: list[dict[str, Any]]
    executive_summary: str