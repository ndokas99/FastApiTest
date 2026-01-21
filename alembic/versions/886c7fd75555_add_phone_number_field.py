"""Add phone number field

Revision ID: 886c7fd75555
Revises: 
Create Date: 2026-01-20 21:34:21.372295

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '886c7fd75555'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'user',
        sa.Column('phoneNumber', sa.String(20), nullable=False)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('user', 'phoneNumber')
