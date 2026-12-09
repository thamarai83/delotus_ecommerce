"""merge commerce and knowledge migration heads

Revision ID: 16eb67e5204d
Revises: 9b4d6f2a1c83, e6ced68ff310
Create Date: 2026-12-09 21:06:39.487328

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '16eb67e5204d'
down_revision: Union[str, Sequence[str], None] = ('9b4d6f2a1c83', 'e6ced68ff310')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
