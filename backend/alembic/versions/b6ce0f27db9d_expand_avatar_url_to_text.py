"""expand_avatar_url_to_text

Revision ID: b6ce0f27db9d
Revises: 8f4c2d91b9ab
Create Date: 2026-05-06 13:05:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "b6ce0f27db9d"
down_revision = "8f4c2d91b9ab"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "users",
        "avatar_url",
        existing_type=sa.String(length=5000),
        type_=sa.Text(),
        existing_nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "users",
        "avatar_url",
        existing_type=sa.Text(),
        type_=sa.String(length=5000),
        existing_nullable=True,
    )
