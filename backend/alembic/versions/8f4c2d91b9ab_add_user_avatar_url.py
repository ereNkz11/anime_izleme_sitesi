"""add_user_avatar_url

Revision ID: 8f4c2d91b9ab
Revises: 73e95bd5b330
Create Date: 2026-05-06 12:20:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "8f4c2d91b9ab"
down_revision = "73e95bd5b330"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("avatar_url", sa.String(length=5000), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "avatar_url")
