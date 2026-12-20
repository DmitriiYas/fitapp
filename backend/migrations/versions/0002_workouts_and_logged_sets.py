"""Create the workouts, planned_exercises and logged_sets tables.

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '0002'
down_revision: str | None = '0001'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create `workouts`, `planned_exercises` and `logged_sets`, as drawn in the ER diagram."""
    op.create_table(
        'workouts',
        sa.Column('id', sa.BigInteger(), primary_key=True),
        sa.Column(
            'user_id',
            sa.BigInteger(),
            sa.ForeignKey('users.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('planned_for', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Text(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint('user_id', 'planned_for', name='uq_workouts_user_id_planned_for'),
        sa.CheckConstraint("status IN ('planned', 'done', 'missed')", name='ck_workouts_status'),
    )
    op.create_table(
        'planned_exercises',
        sa.Column('id', sa.BigInteger(), primary_key=True),
        sa.Column(
            'workout_id',
            sa.BigInteger(),
            sa.ForeignKey('workouts.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('position', sa.SmallInteger(), nullable=False),
        sa.Column('exercise_id', sa.Text(), nullable=False),
        sa.Column('replaced_exercise_id', sa.Text(), nullable=True),
        sa.Column('sets', sa.SmallInteger(), nullable=False),
        sa.Column('target_reps', sa.SmallInteger(), nullable=False),
        sa.Column('weight_kg', sa.Numeric(6, 2), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.UniqueConstraint(
            'workout_id', 'position', name='uq_planned_exercises_workout_id_position'
        ),
    )
    op.create_table(
        'logged_sets',
        sa.Column('id', sa.BigInteger(), primary_key=True),
        sa.Column('client_id', sa.Uuid(), nullable=False),
        sa.Column(
            'user_id',
            sa.BigInteger(),
            sa.ForeignKey('users.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column(
            'planned_exercise_id',
            sa.BigInteger(),
            sa.ForeignKey('planned_exercises.id', ondelete='SET NULL'),
            nullable=True,
        ),
        sa.Column('exercise_id', sa.Text(), nullable=False),
        sa.Column('weight_kg', sa.Numeric(6, 2), nullable=False),
        sa.Column('reps', sa.SmallInteger(), nullable=False),
        sa.Column('rating', sa.Text(), nullable=True),
        sa.Column('performed_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('user_id', 'client_id', name='uq_logged_sets_user_id_client_id'),
    )
    op.create_index('ix_logged_sets_planned_exercise_id', 'logged_sets', ['planned_exercise_id'])


def downgrade() -> None:
    """Drop `logged_sets`, `planned_exercises` and `workouts`."""
    op.drop_table('logged_sets')
    op.drop_table('planned_exercises')
    op.drop_table('workouts')
