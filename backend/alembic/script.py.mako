"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}


# Alembic tarafından üretilen sürüm kimlikleri burada tutulur.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


# Şema güncelleme işlemleri bu fonksiyon içinde tanımlanır.
def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


# Geri alma işlemleri bu fonksiyon içinde tanımlanır.
def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
