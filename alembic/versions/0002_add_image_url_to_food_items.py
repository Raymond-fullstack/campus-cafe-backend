"""add image_url to food_items

Revision ID: 0002_add_image_url_to_food_items
Revises: 0001_initial
Create Date: 2026-05-05
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_add_image_url_to_food_items"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("food_items", sa.Column("image_url", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("food_items", "image_url")