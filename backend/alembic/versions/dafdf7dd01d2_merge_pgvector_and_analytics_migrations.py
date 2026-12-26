"""merge pgvector and analytics migrations

Revision ID: dafdf7dd01d2
Revises: 8421711427b4, a7b8c9d0e1f2
Create Date: 2026-03-23 03:24:57.621678

"""
from collections.abc import Sequence

revision: str = 'dafdf7dd01d2'
down_revision: str | None = ('8421711427b4', 'a7b8c9d0e1f2')
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
