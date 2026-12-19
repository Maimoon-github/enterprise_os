"""Unit tests for Phase 2 Layer 4 PostgreSQL shared state models, helpers, and Alembic migration."""

from __future__ import annotations

import ast
import importlib.util
from datetime import date, timedelta
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from integrations.schemas.business_platform import utc_now
from knowledge.postgres_db import (
    build_engine,
    check_db_health,
    enforce_idempotency,
    expire_pending_approvals,
    update_workflow_run_optimistic,
)
from knowledge.postgres_models import (
    AgentAuditLog,
    Base,
    BrandProfile,
    CanonicalEvent,
    DailyScorecard,
    HitlApproval,
    IdempotencyKey,
    WorkflowRun,
)

SHARED_ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_INI = SHARED_ROOT / "knowledge" / "alembic.ini"
MIGRATION_FILE = SHARED_ROOT / "knowledge" / "alembic" / "versions" / "0001_phase2_core_schema.py"

EXPECTED_TABLES = {
    "canonical_events",
    "idempotency_keys",
    "workflow_runs",
    "hitl_approvals",
    "agent_audit_log",
    "brand_profiles",
    "daily_scorecards",
}


@pytest.fixture
def sqlite_engine():
    """Create an in-memory SQLite engine with all Phase 2 Layer 4 tables."""
    db_engine = build_engine("sqlite:///:memory:")
    Base.metadata.create_all(db_engine)
    yield db_engine
    db_engine.dispose()


@pytest.fixture
def session(sqlite_engine):
    """Provide a SQLAlchemy session bound to the in-memory SQLite engine."""
    SessionFactory = sessionmaker(autocommit=False, autoflush=False, bind=sqlite_engine)
    db = SessionFactory()
    try:
        yield db
    finally:
        db.close()


def test_all_seven_tables_created_via_metadata(sqlite_engine):
    """Verify all 7 required tables exist in Base.metadata and the SQLite schema."""
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES
    inspector = inspect(sqlite_engine)
    assert EXPECTED_TABLES.issubset(set(inspector.get_table_names()))


def test_legal_hold_defaults_false_and_models_persist(session):
    """Verify legal_hold defaults to False and all 7 ORM models persist cleanly."""
    now = utc_now()

    event = CanonicalEvent(
        event_id="evt-001",
        idempotency_key="idem-evt-001",
        source="shopify",
        event_type="order.created",
        taint_level="untrusted_external",
        schema_version="1.0.0",
        payload={"order_id": "ord-1"},
        occurred_at=now,
    )
    run = WorkflowRun(
        run_id="run-001",
        workflow_name="refund_triage",
        status="pending_approval",
    )
    audit = AgentAuditLog(
        audit_id="aud-001",
        actor="chief-of-staff",
        action="request_approval",
        target="workflow:run-001",
        risk_tier="T3",
        outcome="pending",
        details={"reason": "refund > $50"},
    )
    profile = BrandProfile(
        profile_id="bp-001",
        tenant_id="tenant-acme",
        brand_name="Acme Co",
        voice_guidelines={"tone": "warm"},
        policies={"refund_window_days": 30},
    )
    scorecard = DailyScorecard(
        scorecard_id="sc-001",
        scorecard_date=date(2026, 12, 19),
        tenant_id="tenant-acme",
        metrics={"orders": 42},
        open_loops_count=3,
    )

    session.add_all([event, run, audit, profile, scorecard])
    session.commit()

    assert session.get(CanonicalEvent, "evt-001").legal_hold is False
    assert session.get(WorkflowRun, "run-001").legal_hold is False
    assert session.get(WorkflowRun, "run-001").version == 1
    assert session.get(AgentAuditLog, "aud-001").legal_hold is False
    assert session.get(BrandProfile, "bp-001").version == 1
    assert session.get(DailyScorecard, "sc-001").open_loops_count == 3


def test_daily_scorecard_unique_tenant_date(session):
    """Verify unique constraint on (tenant_id, scorecard_date)."""
    session.add(
        DailyScorecard(
            scorecard_id="sc-1",
            scorecard_date=date(2026, 12, 19),
            tenant_id="tenant-1",
            metrics={},
            open_loops_count=0,
        )
    )
    session.commit()

    session.add(
        DailyScorecard(
            scorecard_id="sc-2",
            scorecard_date=date(2026, 12, 19),
            tenant_id="tenant-1",
            metrics={},
            open_loops_count=1,
        )
    )
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_idempotency_ttl_and_deduplication(session):
    """Verify TTL >= 24h enforcement and duplicate key deduplication."""
    with pytest.raises(ValueError, match="at least 24"):
        enforce_idempotency(session, "k-short", "orders", "hash-1", ttl_hours=23)

    is_dup, first = enforce_idempotency(session, "k-1", "orders", "hash-a", ttl_hours=24)
    session.commit()
    assert is_dup is False
    assert isinstance(first, IdempotencyKey)
    assert first.idempotency_key == "k-1"

    is_dup_again, second = enforce_idempotency(session, "k-1", "orders", "hash-b", ttl_hours=48)
    assert is_dup_again is True
    assert second.response_hash == "hash-a"

    # Expired key can be reclaimed on retry
    expired_row = IdempotencyKey(
        idempotency_key="k-expired",
        scope="orders",
        response_hash="old-hash",
        created_at=utc_now() - timedelta(hours=30),
        expires_at=utc_now() - timedelta(hours=1),
    )
    session.add(expired_row)
    session.commit()

    is_dup_expired, refreshed = enforce_idempotency(session, "k-expired", "orders", "new-hash", ttl_hours=24)
    session.commit()
    assert is_dup_expired is False
    assert refreshed.response_hash == "new-hash"


def test_workflow_run_optimistic_concurrency(session):
    """Verify workflow_runs optimistic version bump and conflict detection."""
    run = WorkflowRun(
        run_id="run-opt-1",
        workflow_name="daily_brief",
        status="running",
        current_step="collect_metrics",
    )
    session.add(run)
    session.commit()
    assert run.version == 1

    updated = update_workflow_run_optimistic(
        session,
        "run-opt-1",
        expected_version=1,
        status="completed",
        current_step="done",
    )
    session.commit()
    assert updated.version == 2
    assert updated.status == "completed"
    assert updated.current_step == "done"

    with pytest.raises(ValueError, match="conflict"):
        update_workflow_run_optimistic(session, "run-opt-1", expected_version=1, status="failed")

    with pytest.raises(ValueError, match="conflict"):
        update_workflow_run_optimistic(session, "run-missing", expected_version=1, status="failed")


def test_hitl_approvals_expiry_defaults_to_denied(session):
    """Verify expired pending hitl_approvals transition to denied."""
    now = utc_now()
    session.add(
        WorkflowRun(
            run_id="run-hitl-1",
            workflow_name="refund_flow",
            status="waiting_hitl",
        )
    )
    session.flush()

    expired_pending = HitlApproval(
        approval_id="appr-expired",
        run_id="run-hitl-1",
        risk_tier="T3",
        action_summary="Refund $120",
        payload_hash="abc123",
        expires_at=now - timedelta(minutes=5),
    )
    active_pending = HitlApproval(
        approval_id="appr-active",
        run_id="run-hitl-1",
        risk_tier="T3",
        action_summary="Refund $45",
        payload_hash="def456",
        expires_at=now + timedelta(minutes=30),
    )
    already_approved = HitlApproval(
        approval_id="appr-approved",
        run_id="run-hitl-1",
        risk_tier="T2",
        action_summary="Send digest",
        payload_hash="ghi789",
        status="approved",
        expires_at=now - timedelta(minutes=10),
    )
    session.add_all([expired_pending, active_pending, already_approved])
    session.commit()

    assert expired_pending.status == "pending"

    expired_count = expire_pending_approvals(session, now=now)
    session.commit()
    session.expire_all()

    assert expired_count == 1
    assert session.get(HitlApproval, "appr-expired").status == "denied"
    assert session.get(HitlApproval, "appr-expired").decided_by == "system:expiry"
    assert session.get(HitlApproval, "appr-active").status == "pending"
    assert session.get(HitlApproval, "appr-approved").status == "approved"


def test_db_health_check(sqlite_engine):
    """Verify check_db_health returns True for reachable DB and False for unreachable DB."""
    assert check_db_health(sqlite_engine) is True
    bad_engine = create_engine("sqlite:////nonexistent_dir_phase2_check/unreachable.db")
    try:
        assert check_db_health(bad_engine) is False
    finally:
        bad_engine.dispose()


def test_alembic_migration_syntax_and_loadability(tmp_path, monkeypatch):
    """Verify 0001_phase2_core_schema.py parses, imports, and runs via Alembic."""
    assert MIGRATION_FILE.exists()
    source = MIGRATION_FILE.read_text(encoding="utf-8")
    ast.parse(source, filename=str(MIGRATION_FILE))

    spec = importlib.util.spec_from_file_location("mig_0001", MIGRATION_FILE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.revision == "0001_phase2_core_schema"
    assert callable(module.upgrade)
    assert callable(module.downgrade)

    alembic = pytest.importorskip("alembic")
    from alembic import command
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    assert alembic is not None
    db_file = tmp_path / "alembic_test.db"
    monkeypatch.setenv("POSTGRES_URL", f"sqlite:///{db_file}")

    cfg = Config(str(ALEMBIC_INI))
    script_dir = ScriptDirectory.from_config(cfg)
    assert script_dir.get_current_head() == "0001_phase2_core_schema"

    command.upgrade(cfg, "head")
    test_engine = build_engine(f"sqlite:///{db_file}")
    try:
        assert EXPECTED_TABLES.issubset(set(inspect(test_engine).get_table_names()))
    finally:
        test_engine.dispose()

    command.downgrade(cfg, "base")
    test_engine = build_engine(f"sqlite:///{db_file}")
    try:
        assert EXPECTED_TABLES.isdisjoint(set(inspect(test_engine).get_table_names()))
    finally:
        test_engine.dispose()
