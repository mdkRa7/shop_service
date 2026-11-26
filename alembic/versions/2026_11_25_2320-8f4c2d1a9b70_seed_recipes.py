"""seed recipes

Revision ID: 8f4c2d1a9b70
Revises: 2c06bacc9520
Create Date: 2026-11-25 23:20:00.000000

"""

from typing import Sequence, Union
from uuid import UUID

import sqlalchemy as sa

from alembic import op

revision: str = "8f4c2d1a9b70"
down_revision: Union[str, Sequence[str], None] = "2c06bacc9520"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

RECIPES = [
    {
        "id": UUID("8f4c2d1a-0001-4000-8000-000000000001"),
        "name": "Наполеон",
        "description": "Хрустящие коржи, нежный заварной крем и щепотка ванили.",
        "price": "50.00",
        "image_url": "/images/napoleon.jpg",
        "is_active": True,
    },
    {
        "id": UUID("8f4c2d1a-0002-4000-8000-000000000002"),
        "name": "Красный бархат",
        "description": "Бархатистый бисквит, крем-чиз и свежая малина.",
        "price": "62.00",
        "image_url": "/images/red-velvet.jpg",
        "is_active": True,
    },
    {
        "id": UUID("8f4c2d1a-0003-4000-8000-000000000003"),
        "name": "Фисташковый",
        "description": "Фисташка, маскарпоне и малиновый конфитюр.",
        "price": "68.00",
        "image_url": "/images/pistachio.jpg",
        "is_active": True,
    },
]


def upgrade() -> None:
    recipes = sa.table(
        "recipes",
        sa.column("id", sa.Uuid()),
        sa.column("name", sa.String()),
        sa.column("description", sa.Text()),
        sa.column("price", sa.Numeric(10, 2)),
        sa.column("image_url", sa.String()),
        sa.column("is_active", sa.Boolean()),
    )
    op.bulk_insert(recipes, RECIPES)


def downgrade() -> None:
    ids = ", ".join(f"'{item['id']}'" for item in RECIPES)
    op.execute(f"DELETE FROM recipes WHERE id IN ({ids})")
