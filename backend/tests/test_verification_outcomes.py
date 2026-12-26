"""Exercise the live verification endpoint and early matching exclusions."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest

from app.api.v1.vetting import start_verification
from app.models import User, UserVerification, VerificationStatus, VerificationType
from app.services.matching_filters import (
    FilterReason,
    FilterResultType,
    MatchingQualityFilter,
)
from app.services.trust_score import TrustScoreCalculator
from app.services.verification import (
    EmailVerificationHandler,
    VerificationResult,
    verification_service,
)


@pytest.fixture
def applicant(db):
    user = User(
        clerk_id="test_vetting", email="applicant@example.com", name="Applicant"
    )
    db.add(user)
    db.flush()
    return user


@pytest.mark.parametrize(
    "status",
    [
        VerificationStatus.VERIFIED,
        VerificationStatus.FAILED,
        VerificationStatus.PENDING,
    ],
)
async def test_handler_outcome_is_persisted_and_returned(
    db, applicant, monkeypatch, status
):
    kind = VerificationType.GITHUB
    failed = status == VerificationStatus.FAILED
    expiry = None if failed else datetime.now(UTC) + timedelta(days=1)
    result = VerificationResult(
        success=not failed,
        status=status,
        data={"method": "profile_check"},
        error_message="Verification failed" if failed else None,
        expires_at=expiry,
    )
    verify = AsyncMock(return_value=result)
    monkeypatch.setattr(verification_service.handlers[kind], "verify", verify)

    response = await start_verification(kind, applicant, db)
    saved = db.query(UserVerification).filter_by(user_id=applicant.id).one()
    assert response.id == saved.id
    assert response.status == saved.status == status.value
    assert response.failure_reason == saved.failure_reason == result.error_message
    assert response.verification_data == saved.verification_data == result.data
    assert response.expires_at == saved.expires_at == expiry
    assert (response.verified_at is not None) == (status == VerificationStatus.VERIFIED)
    assert verification_service.is_user_verified(str(applicant.id), kind, db) == (
        status == VerificationStatus.VERIFIED
    )

    if status == VerificationStatus.PENDING:
        duplicate = await start_verification(kind, applicant, db)
        assert duplicate.id == response.id
    verify.assert_awaited_once_with(applicant)


async def test_email_challenge_stays_private(db, applicant, monkeypatch):
    kind = VerificationType.EMAIL
    monkeypatch.setitem(verification_service.handlers, kind, EmailVerificationHandler())
    response = await start_verification(kind, applicant, db)
    assert response.status == VerificationStatus.PENDING.value
    assert response.verification_data is None
    saved = db.query(UserVerification).filter_by(user_id=applicant.id).one()
    assert saved.verification_data == {"method": "email_link"}


@pytest.mark.parametrize(
    ("active", "banned", "reason"),
    [
        (False, False, FilterReason.INACTIVE),
        (True, True, FilterReason.BANNED),
    ],
)
def test_excluded_users_stay_blocked(db, applicant, active, banned, reason):
    applicant.is_active = active
    applicant.is_banned = banned
    result = MatchingQualityFilter().can_appear_in_matches(applicant, db)
    assert not result.allowed
    assert result.result_type == FilterResultType.BLOCKED
    assert result.reason == reason


async def test_public_github_profile_does_not_prove_ownership(
    db, applicant, monkeypatch
):
    applicant.github_url = "https://github.com/example"
    kind = VerificationType.GITHUB
    handler = verification_service.handlers[kind]
    profile = {"name": "Example", "public_repos": 12, "followers": 20}
    monkeypatch.setattr(
        handler, "_fetch_github_profile", AsyncMock(return_value=profile)
    )
    monkeypatch.setattr(handler, "github_token", None)

    response = await start_verification(kind, applicant, db)

    assert response.status == VerificationStatus.PENDING.value
    assert response.verified_at is None
    assert not verification_service.is_user_verified(str(applicant.id), kind, db)
    assert (
        TrustScoreCalculator()._calculate_github_score(
            applicant.github_url, applicant, db
        )
        == 25
    )


async def test_recognized_email_suffix_does_not_prove_ownership(db, applicant):
    applicant.email = "applicant@example.edu"
    kind = VerificationType.DOMAIN

    response = await start_verification(kind, applicant, db)

    assert response.status == VerificationStatus.PENDING.value
    assert response.verified_at is None
    assert not verification_service.is_user_verified(str(applicant.id), kind, db)
    assert (
        TrustScoreCalculator()._calculate_email_domain_score(
            applicant.email, applicant, db
        )
        == 75
    )


@pytest.mark.parametrize("nested", [False, True])
def test_verified_github_activity_uses_both_profile_formats(db, applicant, nested):
    applicant.github_url = "https://github.com/example"
    profile = {"public_repos": 12, "followers": 20}
    db.add(
        UserVerification(
            user_id=applicant.id,
            verification_type=VerificationType.GITHUB.value,
            status=VerificationStatus.VERIFIED.value,
            verification_data={"profile_data": profile} if nested else profile,
        )
    )
    db.flush()

    assert (
        TrustScoreCalculator()._calculate_github_score(
            applicant.github_url, applicant, db
        )
        == 44
    )
