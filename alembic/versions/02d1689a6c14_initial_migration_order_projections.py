"""Initial migration: order projections

Revision ID: 02d1689a6c14
Revises: 
Create Date: 2025-12-12 17:11:00.828554

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '02d1689a6c14'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Drop old tables if they exist (migration from raw SQL to SQLAlchemy)
    op.execute("DROP TABLE IF EXISTS order_projections CASCADE")
    op.execute("DROP TABLE IF EXISTS projection_offsets CASCADE")
    
    # Create order_projections table
    op.create_table(
        'order_projections',
        sa.Column('order_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('customer', sa.Text(), nullable=False),
        sa.Column('total_amount', sa.Numeric(precision=20, scale=2), nullable=False),
        sa.Column('paid_amount', sa.Numeric(precision=20, scale=2), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('order_id')
    )
    
    # Create projection_offsets table
    op.create_table(
        'projection_offsets',
        sa.Column('projection_name', sa.String(), nullable=False),
        sa.Column('last_notification', sa.BigInteger(), nullable=True),
        sa.PrimaryKeyConstraint('projection_name')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('projection_offsets')
    op.drop_table('order_projections')
