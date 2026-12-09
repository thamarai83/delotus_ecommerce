"""add order approvals and support tickets

Revision ID: 9b4d6f2a1c83
Revises: 7d2e1a5c9f31
Create Date: 2026-12-09 20:15:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "9b4d6f2a1c83"
down_revision: Union[str, Sequence[str], None] = "7d2e1a5c9f31"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "order_approvals",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("approval_token", sa.String(length=128), nullable=False),
        sa.Column("session_id", sa.String(length=100), nullable=False),
        sa.Column("cart_snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("total_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("used_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("approval_token"),
    )
    op.create_index(
        "ix_order_approvals_session_id",
        "order_approvals",
        ["session_id"],
        unique=False,
    )
    op.create_table(
        "support_tickets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ticket_number", sa.String(length=50), nullable=False),
        sa.Column("session_id", sa.String(length=100), nullable=False),
        sa.Column("customer_query", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("gmail_status", sa.String(length=20), nullable=False),
        sa.Column("gmail_message_id", sa.String(length=200)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ticket_number"),
    )
    op.create_index(
        "ix_support_tickets_session_id",
        "support_tickets",
        ["session_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_support_tickets_session_id",
        table_name="support_tickets",
    )
    op.drop_table("support_tickets")
    op.drop_index(
        "ix_order_approvals_session_id",
        table_name="order_approvals",
    )
    op.drop_table("order_approvals")
