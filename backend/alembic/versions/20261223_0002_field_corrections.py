"""human field corrections

Revision ID: 20261223_0002
Revises: 20261220_0001
Create Date: 2026-12-23
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20261223_0002"
down_revision: Union[str, None] = "20261220_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "field_corrections",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("result_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_name", sa.String(length=64), nullable=False),
        sa.Column("original_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("corrected_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["result_id"], ["processing_results.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_field_corrections_document_id", "field_corrections", ["document_id"])
    op.create_index("ix_field_corrections_result_id", "field_corrections", ["result_id"])
    op.create_index("ix_field_corrections_created_at", "field_corrections", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_field_corrections_created_at", table_name="field_corrections")
    op.drop_index("ix_field_corrections_result_id", table_name="field_corrections")
    op.drop_index("ix_field_corrections_document_id", table_name="field_corrections")
    op.drop_table("field_corrections")
