"""Phase 2 Layer 4 core PostgreSQL schema migration.

Revision ID: 0001_phase2_core_schema
Revises:
Create Date: 2026-12-19 00:00:00
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001_phase2_core_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

JSONB_VARIANT = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "canonical_events",
        sa.Column("event_id", sa.String(length=128), nullable=False),
        sa.Column("parent_id", sa.String(length=128), nullable=True),
        sa.Column("traceparent", sa.String(length=128), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("source", sa.String(length=128), nullable=False),
        sa.Column("event_type", sa.String(length=128), nullable=False),
        sa.Column("taint_level", sa.String(length=32), nullable=False),
        sa.Column("schema_version", sa.String(length=32), nullable=False),
        sa.Column("payload", JSONB_VARIANT, nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("legal_hold", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.PrimaryKeyConstraint("event_id", name="pk_canonical_events"),
        sa.UniqueConstraint("idempotency_key", name="uq_canonical_events_idempotency_key"),
    )
    op.create_index("ix_canonical_events_occurred_at", "canonical_events", ["occurred_at"], unique=False)

    op.create_table(
        "idempotency_keys",
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("scope", sa.String(length=128), nullable=False),
        sa.Column("response_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("idempotency_key", name="pk_idempotency_keys"),
    )
    op.create_index("ix_idempotency_keys_created_at", "idempotency_keys", ["created_at"], unique=False)

    op.create_table(
        "workflow_runs",
        sa.Column("run_id", sa.String(length=128), nullable=False),
        sa.Column("workflow_name", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("traceparent", sa.String(length=128), nullable=True),
        sa.Column("current_step", sa.String(length=128), nullable=True),
        sa.Column("checkpoint_ref", sa.String(length=128), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("legal_hold", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("run_id", name="pk_workflow_runs"),
    )
    op.create_index("ix_workflow_runs_created_at", "workflow_runs", ["created_at"], unique=False)

    op.create_table(
        "hitl_approvals",
        sa.Column("approval_id", sa.String(length=128), nullable=False),
        sa.Column("run_id", sa.String(length=128), nullable=False),
        sa.Column("risk_tier", sa.String(length=8), nullable=False),
        sa.Column("action_summary", sa.String(length=512), nullable=False),
        sa.Column("payload_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("decided_by", sa.String(length=128), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["workflow_runs.run_id"], name="fk_hitl_approvals_run_id_workflow_runs"),
        sa.PrimaryKeyConstraint("approval_id", name="pk_hitl_approvals"),
    )
    op.create_index("ix_hitl_approvals_created_at", "hitl_approvals", ["created_at"], unique=False)

    op.create_table(
        "agent_audit_log",
        sa.Column("audit_id", sa.String(length=128), nullable=False),
        sa.Column("traceparent", sa.String(length=128), nullable=True),
        sa.Column("actor", sa.String(length=128), nullable=False),
        sa.Column("action", sa.String(length=128), nullable=False),
        sa.Column("target", sa.String(length=256), nullable=False),
        sa.Column("risk_tier", sa.String(length=8), nullable=False),
        sa.Column("outcome", sa.String(length=64), nullable=False),
        sa.Column("details", JSONB_VARIANT, nullable=False),
        sa.Column("legal_hold", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("audit_id", name="pk_agent_audit_log"),
    )
    op.create_index("ix_agent_audit_log_created_at", "agent_audit_log", ["created_at"], unique=False)

    op.create_table(
        "brand_profiles",
        sa.Column("profile_id", sa.String(length=128), nullable=False),
        sa.Column("tenant_id", sa.String(length=128), nullable=False),
        sa.Column("brand_name", sa.String(length=256), nullable=False),
        sa.Column("voice_guidelines", JSONB_VARIANT, nullable=False),
        sa.Column("policies", JSONB_VARIANT, nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("profile_id", name="pk_brand_profiles"),
    )
    op.create_index("ix_brand_profiles_tenant_id", "brand_profiles", ["tenant_id"], unique=True)

    op.create_table(
        "daily_scorecards",
        sa.Column("scorecard_id", sa.String(length=128), nullable=False),
        sa.Column("scorecard_date", sa.Date(), nullable=False),
        sa.Column("tenant_id", sa.String(length=128), nullable=False),
        sa.Column("metrics", JSONB_VARIANT, nullable=False),
        sa.Column("open_loops_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("scorecard_id", name="pk_daily_scorecards"),
        sa.UniqueConstraint("tenant_id", "scorecard_date", name="uq_daily_scorecards_tenant_id"),
    )
    op.create_index("ix_daily_scorecards_scorecard_date", "daily_scorecards", ["scorecard_date"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_daily_scorecards_scorecard_date", table_name="daily_scorecards")
    op.drop_table("daily_scorecards")

    op.drop_index("ix_brand_profiles_tenant_id", table_name="brand_profiles")
    op.drop_table("brand_profiles")

    op.drop_index("ix_agent_audit_log_created_at", table_name="agent_audit_log")
    op.drop_table("agent_audit_log")

    op.drop_index("ix_hitl_approvals_created_at", table_name="hitl_approvals")
    op.drop_table("hitl_approvals")

    op.drop_index("ix_workflow_runs_created_at", table_name="workflow_runs")
    op.drop_table("workflow_runs")

    op.drop_index("ix_idempotency_keys_created_at", table_name="idempotency_keys")
    op.drop_table("idempotency_keys")

    op.drop_index("ix_canonical_events_occurred_at", table_name="canonical_events")
    op.drop_table("canonical_events")
