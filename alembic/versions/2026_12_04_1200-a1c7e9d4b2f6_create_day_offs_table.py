"""create day offs table

Revision ID: a1c7e9d4b2f6
Revises: 8f4c2d1a9b70
Create Date: 2026-12-04 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1c7e9d4b2f6"
down_revision: Union[str, Sequence[str], None] = "8f4c2d1a9b70"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "day_offs",
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("day", name=op.f("pk_day_offs")),
    )


def downgrade() -> None:
    op.drop_table("day_offs")
