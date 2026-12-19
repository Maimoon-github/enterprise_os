"""Database engine and ORM models for the Business Platform simulator."""

from datetime import datetime
from sqlalchemy import Boolean, DateTime, Integer, MetaData, String, Text, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import StaticPool

from integrations.schemas.business_platform import (
    JSONB_TYPE,
    NAMING_CONVENTION,
    utc_now,
)


def build_engine(database_url: str):
    """Build SQLAlchemy engine with appropriate settings for different database types."""
    if database_url.startswith("sqlite:///:memory:"):
        engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    elif database_url.startswith("sqlite:"):
        engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False},
        )
    else:
        # PostgreSQL and other databases
        engine = create_engine(database_url, pool_pre_ping=True)
    
    # Attach event listener to enable foreign keys for all SQLite databases
    if database_url.startswith("sqlite:"):
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    return engine


class SimulatorBase(DeclarativeBase):
    """Base class for simulator ORM models."""
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


# Webhook target model
class WebhookTargetORM(SimulatorBase):
    """ORM model for webhook targets."""
    __tablename__ = "webhook_targets"
    
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    topics: Mapped[list[str]] = mapped_column(JSONB_TYPE, nullable=False, default=list)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


# Webhook delivery model
class WebhookDeliveryORM(SimulatorBase):
    """ORM model for webhook deliveries."""
    __tablename__ = "webhook_deliveries"
    
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    scenario_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    event_id: Mapped[str] = mapped_column(String(128))
    event_type: Mapped[str] = mapped_column(String(64))
    shopify_topic: Mapped[str] = mapped_column(String(64))
    webhook_id: Mapped[str] = mapped_column(String(128))
    idempotency_key: Mapped[str] = mapped_column(String(128))
    traceparent: Mapped[str] = mapped_column(String(128))
    target_url: Mapped[str] = mapped_column(String(500))
    request_headers: Mapped[dict[str, str]] = mapped_column(JSONB_TYPE, nullable=False, default=dict)
    payload_json: Mapped[str] = mapped_column(Text)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    delivery_status: Mapped[str] = mapped_column(String(32))
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_detail: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


__all__ = ["SimulatorBase", "WebhookDeliveryORM", "WebhookTargetORM", "build_engine"]