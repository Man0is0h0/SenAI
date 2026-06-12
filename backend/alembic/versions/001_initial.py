"""Initial migration schema baseline

Revision ID: 001_initial
Revises: None
Create Date: 2026-06-09T17:24:17Z

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Baseline migration: tables are automatically managed via Base.metadata.create_all on startup in development.
    # Production PostgreSQL migrations should execute raw schema SQL definitions.
    pass


def downgrade() -> None:
    pass
