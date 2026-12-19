"""Controlled data access, payload contracts, and guardrails for Layer 2b Qdrant."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from qdrant_client.models import FieldCondition, Filter, MatchAny, MatchValue

TaintLevel = Literal["trusted_internal", "untrusted_external"]
AccessLevel = Literal["public", "internal", "private"]


@dataclass(frozen=True)
class QdrantCollectionSpec:
    """Specification for a canonical Qdrant collection."""

    name: str
    taint_level: TaintLevel
    embedding_model: str
    embedding_dim: int


COLLECTION_SPECS: dict[str, QdrantCollectionSpec] = {
    "brand_guidelines": QdrantCollectionSpec(
        name="brand_guidelines",
        taint_level="trusted_internal",
        embedding_model="bge-small-en-v1.5",
        embedding_dim=384,
    ),
    "support_policies": QdrantCollectionSpec(
        name="support_policies",
        taint_level="trusted_internal",
        embedding_model="bge-small-en-v1.5",
        embedding_dim=384,
    ),
    "sales_playbooks": QdrantCollectionSpec(
        name="sales_playbooks",
        taint_level="trusted_internal",
        embedding_model="bge-small-en-v1.5",
        embedding_dim=384,
    ),
    "market_intel_tainted": QdrantCollectionSpec(
        name="market_intel_tainted",
        taint_level="untrusted_external",
        embedding_model="bge-small-en-v1.5",
        embedding_dim=384,
    ),
}


class QdrantDocumentPayload(BaseModel):
    """Canonical Qdrant payload contract enforcing all 12 mandatory fields."""

    model_config = ConfigDict(extra="forbid")

    doc_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)
    source_agent: str = Field(min_length=1)
    taint_level: TaintLevel
    pii_redacted: bool
    schema_version: str = Field(min_length=1)
    ingested_at: str = Field(min_length=1)
    retention_ttl_days: int = Field(ge=1)
    tenant_id: str = Field(min_length=1)
    access_level: AccessLevel
    embedding_model: str = Field(min_length=1)
    embedding_dim: int = Field(ge=1)

    @field_validator("ingested_at")
    @classmethod
    def _validate_ingested_at_iso8601(cls, value: str) -> str:
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError(f"Invalid ISO-8601 timestamp for ingested_at: {value}") from exc
        return value


_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def _detect_unredacted_pii(text: str) -> list[str]:
    """Detect common unredacted PII patterns (email, SSN, card-like digits) in text."""
    hits: list[str] = []
    if _EMAIL_RE.search(text):
        hits.append("email")
    if _SSN_RE.search(text):
        hits.append("ssn")
    if _CARD_RE.search(text):
        hits.append("card")
    return hits


def validate_payload_for_collection(
    collection_name: str,
    payload: QdrantDocumentPayload | dict[str, Any],
    *,
    is_raw_openbooks_pii: bool = False,
    is_unposted_financial_draft: bool = False,
    text_content: str = "",
) -> QdrantDocumentPayload:
    """Validate payload and content flags fail-closed against the collection spec."""
    spec = COLLECTION_SPECS.get(collection_name)
    if spec is None:
        raise ValueError(f"Unknown collection: {collection_name}")

    validated = (
        payload
        if isinstance(payload, QdrantDocumentPayload)
        else QdrantDocumentPayload.model_validate(payload)
    )

    if validated.taint_level != spec.taint_level:
        raise ValueError(
            f"Taint level mismatch for {collection_name}: "
            f"expected '{spec.taint_level}', got '{validated.taint_level}'"
        )

    if validated.embedding_model != spec.embedding_model:
        raise ValueError(
            f"Embedding model mismatch for {collection_name}: "
            f"expected '{spec.embedding_model}', got '{validated.embedding_model}'"
        )

    if validated.embedding_dim != spec.embedding_dim:
        raise ValueError(
            f"Embedding dimension mismatch for {collection_name}: "
            f"expected {spec.embedding_dim}, got {validated.embedding_dim}"
        )

    if validated.pii_redacted is not True:
        raise ValueError("Payload rejected: pii_redacted must be True before Qdrant ingestion")

    if is_raw_openbooks_pii:
        raise PermissionError("Raw OpenBooks PII is forbidden in Qdrant")

    if is_unposted_financial_draft:
        raise PermissionError("Unposted financial drafts are forbidden in Qdrant")

    if text_content:
        hits = _detect_unredacted_pii(text_content)
        if hits:
            raise ValueError(f"Unredacted PII detected in text_content: {', '.join(hits)}")

    return validated


def build_acl_filter(
    tenant_id: str,
    allowed_access_levels: Sequence[AccessLevel],
    allowed_taint_levels: Sequence[TaintLevel] | None = None,
) -> Filter:
    """Build a fail-closed Qdrant ACL filter scoped to tenant and access levels."""
    if not tenant_id or not tenant_id.strip():
        raise ValueError("tenant_id cannot be empty")

    if not allowed_access_levels:
        raise ValueError("allowed_access_levels cannot be empty")

    must_conditions = [
        FieldCondition(key="tenant_id", match=MatchValue(value=tenant_id)),
        FieldCondition(key="access_level", match=MatchAny(any=list(allowed_access_levels))),
    ]

    if allowed_taint_levels is not None:
        if not allowed_taint_levels:
            raise ValueError("allowed_taint_levels cannot be empty when provided")
        must_conditions.append(
            FieldCondition(key="taint_level", match=MatchAny(any=list(allowed_taint_levels)))
        )

    return Filter(must=must_conditions)


def assert_can_delete(legal_hold: bool, doc_id: str) -> None:
    """Reject deletion of documents under active legal hold."""
    if legal_hold:
        raise PermissionError(f"Cannot delete document {doc_id} - it is under legal hold")
