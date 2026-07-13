"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-07-13

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "reps",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "hcps",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("specialty", sa.String(255), nullable=False),
        sa.Column("institution", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column(
            "tier",
            sa.Enum("A", "B", "C", name="hcp_tier"),
            nullable=False,
            server_default="B",
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_hcps_name", "hcps", ["name"])

    op.create_table(
        "materials",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column(
            "type",
            sa.Enum("material", "sample", name="material_type"),
            nullable=False,
        ),
        sa.Column("category", sa.String(255), nullable=True),
        sa.Column("description", sa.String(1000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_materials_name", "materials", ["name"])

    op.create_table(
        "interactions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "hcp_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("hcps.id"),
            nullable=False,
        ),
        sa.Column(
            "rep_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("reps.id"),
            nullable=False,
        ),
        sa.Column(
            "interaction_type",
            sa.Enum("meeting", "call", "email", "conference", "virtual", name="interaction_type"),
            nullable=False,
        ),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("time", sa.Time(), nullable=True),
        sa.Column("attendees", postgresql.ARRAY(sa.String()), nullable=False, server_default="{}"),
        sa.Column("topics_discussed", sa.Text(), nullable=True),
        sa.Column(
            "sentiment",
            sa.Enum("positive", "neutral", "negative", name="sentiment"),
            nullable=False,
            server_default="neutral",
        ),
        sa.Column("outcomes", sa.Text(), nullable=True),
        sa.Column("follow_up_actions", sa.Text(), nullable=True),
        sa.Column("ai_suggested_follow_ups", postgresql.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "source",
            sa.Enum("form", "chat", name="interaction_source"),
            nullable=False,
            server_default="form",
        ),
        sa.Column("raw_chat_text", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
        ),
    )

    op.create_table(
        "interaction_materials",
        sa.Column(
            "interaction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("interactions.id"),
            primary_key=True,
        ),
        sa.Column(
            "material_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("materials.id"),
            primary_key=True,
        ),
        sa.Column("quantity", sa.Integer(), nullable=True),
    )

    op.create_table(
        "chat_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "role",
            sa.Enum("user", "assistant", "tool", name="chat_role"),
            nullable=False,
        ),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("tool_name", sa.String(255), nullable=True),
        sa.Column("tool_output", postgresql.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_chat_messages_session_id", "chat_messages", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_chat_messages_session_id", table_name="chat_messages")
    op.drop_table("chat_messages")
    op.drop_table("interaction_materials")
    op.drop_table("interactions")
    op.drop_index("ix_materials_name", table_name="materials")
    op.drop_table("materials")
    op.drop_index("ix_hcps_name", table_name="hcps")
    op.drop_table("hcps")
    op.drop_table("reps")

    sa.Enum(name="chat_role").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="interaction_source").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="sentiment").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="interaction_type").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="material_type").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="hcp_tier").drop(op.get_bind(), checkfirst=True)
