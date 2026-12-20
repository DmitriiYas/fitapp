"""Create the training_days table.

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '0003'
down_revision: str | None = '0002'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create `training_days`: the weekdays a user trains on, with the time and the gym."""
    op.create_table(
        'training_days',
        sa.Column(
            'user_id',
            sa.BigInteger(),
            sa.ForeignKey('users.id', ondelete='CASCADE'),
            primary_key=True,
        ),
        sa.Column('weekday', sa.SmallInteger(), primary_key=True),
        sa.Column('start_time', sa.Time(), nullable=False),
        sa.Column('gym', sa.Text(), nullable=False),
        sa.CheckConstraint('weekday BETWEEN 1 AND 7', name='ck_training_days_weekday'),
    )


def downgrade() -> None:
    """Drop `training_days`."""
    op.drop_table('training_days')
