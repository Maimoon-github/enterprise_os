"""PostgreSQL database helpers for Phase 2 Layer 4 shared state."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import Engine, create_engine, event, select, text, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from integrations.schemas.business_platform import utc_now

from .postgres_models import HitlApproval, IdempotencyKey, WorkflowRun

POSTGRES_URL = os.environ.get(
    "POSTGRES_URL",
    "postgresql+psycopg://cos_admin:change_me_local_dev@127.0.0.1:15432/business_os",
)


def _as_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes (e.g. returned by SQLite) to UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def build_engine(database_url: str = POSTGRES_URL) -> Engine:
    """Build SQLAlchemy engine configured for SQLite (tests) or PostgreSQL 16."""
    if database_url.startswith("sqlite:///:memory:"):
        target_engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    elif database_url.startswith("sqlite:"):
        target_engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False},
        )
    else:
        target_engine = create_engine(database_url, pool_pre_ping=True)

    if database_url.startswith("sqlite:"):
        @event.listens_for(target_engine, "connect")
        def _enable_sqlite_fk(dbapi_connection: Any, _connection_record: Any) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return target_engine


engine = build_engine(POSTGRES_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def check_db_health(target_engine: Engine | None = None) -> bool:
    """Check whether the target database responds to a simple SELECT 1."""
    db_engine = engine if target_engine is None else target_engine
    try:
        with db_engine.connect() as conn:
            conn.execute(text("SELECT 1")).fetchone()
        return True
    except SQLAlchemyError:
        return False


def expire_pending_approvals(session: Session, now: datetime | None = None) -> int:
    """Expire pending HITL approvals past expires_at, defaulting status to denied."""
    cutoff = utc_now() if now is None else _as_utc(now)
    result = session.execute(
        update(HitlApproval)
        .where(
            HitlApproval.status == "pending",
            HitlApproval.expires_at.is_not(None),
            HitlApproval.expires_at <= cutoff,
        )
        .values(
            status="denied",
            decided_at=cutoff,
            decided_by="system:expiry",
        )
        .execution_options(synchronize_session=False)
    )
    session.flush()
    return int(result.rowcount or 0)


def enforce_idempotency(
    session: Session,
    key: str,
    scope: str,
    response_hash: str,
    ttl_hours: int = 24,
) -> tuple[bool, IdempotencyKey]:
    """Enforce idempotency keys with a mandatory minimum TTL of 24 hours.

    Returns ``(is_duplicate, record)``.
    """
    if ttl_hours < 24:
        raise ValueError("ttl_hours must be at least 24")

    now = utc_now()
    expires_at = now + timedelta(hours=ttl_hours)
    existing = session.get(IdempotencyKey, key)

    if existing is not None:
        if _as_utc(existing.expires_at) > now:
            return True, existing
        existing.scope = scope
        existing.response_hash = response_hash
        existing.created_at = now
        existing.expires_at = expires_at
        session.flush()
        return False, existing

    record = IdempotencyKey(
        idempotency_key=key,
        scope=scope,
        response_hash=response_hash,
        created_at=now,
        expires_at=expires_at,
    )
    session.add(record)
    session.flush()
    return False, record


def update_workflow_run_optimistic(
    session: Session,
    run_id: str,
    expected_version: int,
    **fields: Any,
) -> WorkflowRun:
    """Atomically update a WorkflowRun if its version matches expected_version.

    Raises ValueError if the run does not exist or another writer bumped version.
    """
    if "version" in fields or "run_id" in fields:
        raise ValueError("Cannot directly override run_id or version in fields")

    result = session.execute(
        update(WorkflowRun)
        .where(
            WorkflowRun.run_id == run_id,
            WorkflowRun.version == expected_version,
        )
        .values(
            **fields,
            version=expected_version + 1,
            updated_at=utc_now(),
        )
    )
    if (result.rowcount or 0) == 0:
        raise ValueError(
            f"Optimistic concurrency conflict or missing workflow_run: run_id={run_id}, expected_version={expected_version}"
        )

    session.flush()
    return session.scalars(
        select(WorkflowRun)
        .where(WorkflowRun.run_id == run_id)
        .execution_options(populate_existing=True)
    ).one()
