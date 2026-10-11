"""Create the set_logs table.

Revision ID: 0001
Revises:
"""
import sqlalchemy as sa
from alembic import op

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'set_logs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('exercise_id', sa.String(length=64), nullable=False),
        sa.Column('weight_kg', sa.Float(), nullable=False),
        sa.Column('reps', sa.Integer(), nullable=False),
        sa.Column('logged_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_set_logs_exercise_id', 'set_logs', ['exercise_id'])


def downgrade() -> None:
    op.drop_index('ix_set_logs_exercise_id', table_name='set_logs')
    op.drop_table('set_logs')
