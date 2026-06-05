"""add_user_custom_lists

Revision ID: c39fdce8127e
Revises: b6ce0f27db9d
Create Date: 2026-05-06 19:30:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "c39fdce8127e"
down_revision = "b6ce0f27db9d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_lists",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "name", name="uq_user_lists_user_id_name"),
    )
    op.create_index(op.f("ix_user_lists_id"), "user_lists", ["id"], unique=False)
    op.create_index(op.f("ix_user_lists_user_id"), "user_lists", ["user_id"], unique=False)

    op.create_table(
        "user_list_items",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("list_id", sa.Integer(), nullable=False),
        sa.Column("anime_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["anime_id"], ["animes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["list_id"], ["user_lists.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("list_id", "anime_id", name="uq_user_list_items_list_id_anime_id"),
    )
    op.create_index(op.f("ix_user_list_items_anime_id"), "user_list_items", ["anime_id"], unique=False)
    op.create_index(op.f("ix_user_list_items_id"), "user_list_items", ["id"], unique=False)
    op.create_index(op.f("ix_user_list_items_list_id"), "user_list_items", ["list_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_user_list_items_list_id"), table_name="user_list_items")
    op.drop_index(op.f("ix_user_list_items_id"), table_name="user_list_items")
    op.drop_index(op.f("ix_user_list_items_anime_id"), table_name="user_list_items")
    op.drop_table("user_list_items")

    op.drop_index(op.f("ix_user_lists_user_id"), table_name="user_lists")
    op.drop_index(op.f("ix_user_lists_id"), table_name="user_lists")
    op.drop_table("user_lists")
