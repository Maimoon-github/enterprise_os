"""Unit tests for Qdrant ACL schema, guardrails, and bootstrapper (in-memory)."""

from __future__ import annotations

import uuid

import pytest
from pydantic import ValidationError
from qdrant_client import QdrantClient
from qdrant_client.models import Filter

from knowledge.qdrant_acl import (
    COLLECTION_SPECS,
    QdrantDocumentPayload,
    assert_can_delete,
    build_acl_filter,
    validate_payload_for_collection,
)
from knowledge.qdrant_bootstrap import (
    QDRANT_URL,
    bootstrap_collections,
    build_qdrant_client,
    search_with_acl,
    upsert_validated_point,
)


def _make_payload(**overrides) -> dict:
    base = {
        "doc_id": "doc-1",
        "chunk_id": "chunk-1",
        "source_agent": "chief-of-staff",
        "taint_level": "trusted_internal",
        "pii_redacted": True,
        "schema_version": "1.0.0",
        "ingested_at": "2026-12-19T12:00:00Z",
        "retention_ttl_days": 90,
        "tenant_id": "tenant-alpha",
        "access_level": "internal",
        "embedding_model": "bge-small-en-v1.5",
        "embedding_dim": 384,
    }
    base.update(overrides)
    return base


def test_qdrant_url_default_and_client_factory() -> None:
    """Default QDRANT_URL matches contract and memory factory works."""
    assert QDRANT_URL == "http://127.0.0.1:16333"
    client = build_qdrant_client(":memory:")
    assert isinstance(client, QdrantClient)


def test_idempotent_bootstrap() -> None:
    """Bootstrap creates all 4 canonical collections idempotently."""
    client = QdrantClient(":memory:")

    collections1 = bootstrap_collections(client)
    collections2 = bootstrap_collections(client)

    expected = {
        "brand_guidelines",
        "support_policies",
        "sales_playbooks",
        "market_intel_tainted",
    }
    assert set(collections1) == expected
    assert set(collections2) == expected
    for name in COLLECTION_SPECS:
        assert client.collection_exists(name)


def test_valid_upsert_and_search_with_acl() -> None:
    """Valid upsert and search succeeds when tenant and access_level match."""
    client = QdrantClient(":memory:")
    bootstrap_collections(client)

    vector = [0.1] * 384
    point_id = str(uuid.uuid4())
    upsert_validated_point(
        client,
        "brand_guidelines",
        point_id,
        vector,
        _make_payload(tenant_id="tenant-alpha", access_level="internal"),
    )

    hits = search_with_acl(
        client,
        "brand_guidelines",
        vector,
        tenant_id="tenant-alpha",
        allowed_access_levels=["public", "internal"],
        allowed_taint_levels=["trusted_internal"],
    )
    assert len(hits) == 1
    assert hits[0].payload["doc_id"] == "doc-1"
    assert hits[0].payload["tenant_id"] == "tenant-alpha"

    # Access level mismatch returns 0 results
    denied_hits = search_with_acl(
        client,
        "brand_guidelines",
        vector,
        tenant_id="tenant-alpha",
        allowed_access_levels=["public"],
    )
    assert denied_hits == []


def test_cross_tenant_search_returns_zero_results() -> None:
    """Cross-tenant query returns 0 results."""
    client = QdrantClient(":memory:")
    bootstrap_collections(client)

    vector = [0.2] * 384
    upsert_validated_point(
        client,
        "brand_guidelines",
        str(uuid.uuid4()),
        vector,
        _make_payload(tenant_id="tenant-alpha", access_level="internal"),
    )

    hits = search_with_acl(
        client,
        "brand_guidelines",
        vector,
        tenant_id="tenant-beta",
        allowed_access_levels=["public", "internal", "private"],
    )
    assert len(hits) == 0


def test_taint_level_mismatch_rejected() -> None:
    """Mismatched taint_level is rejected fail-closed."""
    with pytest.raises(ValueError, match="Taint level mismatch"):
        validate_payload_for_collection(
            "brand_guidelines",
            _make_payload(taint_level="untrusted_external"),
        )

    with pytest.raises(ValueError, match="Taint level mismatch"):
        validate_payload_for_collection(
            "market_intel_tainted",
            _make_payload(taint_level="trusted_internal"),
        )


def test_embedding_model_and_dim_mismatch_rejected() -> None:
    """Mismatched embedding_model, embedding_dim, or vector dim is rejected."""
    with pytest.raises(ValueError, match="Embedding model mismatch"):
        validate_payload_for_collection(
            "brand_guidelines",
            _make_payload(embedding_model="text-embedding-3-small"),
        )

    with pytest.raises(ValueError, match="Embedding dimension mismatch"):
        validate_payload_for_collection(
            "brand_guidelines",
            _make_payload(embedding_dim=1536),
        )

    client = QdrantClient(":memory:")
    bootstrap_collections(client)
    with pytest.raises(ValueError, match="Vector dimension mismatch"):
        upsert_validated_point(
            client,
            "brand_guidelines",
            str(uuid.uuid4()),
            [0.1] * 128,
            _make_payload(),
        )


def test_pii_and_draft_guardrails_rejected() -> None:
    """pii_redacted=False, is_raw_openbooks_pii=True, and unposted draft are rejected."""
    with pytest.raises(ValueError, match="pii_redacted"):
        validate_payload_for_collection(
            "support_policies",
            _make_payload(pii_redacted=False),
        )

    with pytest.raises(PermissionError, match="OpenBooks PII"):
        validate_payload_for_collection(
            "support_policies",
            _make_payload(pii_redacted=True),
            is_raw_openbooks_pii=True,
        )

    with pytest.raises(PermissionError, match="Unposted financial drafts"):
        validate_payload_for_collection(
            "sales_playbooks",
            _make_payload(pii_redacted=True),
            is_unposted_financial_draft=True,
        )


def test_payload_schema_forbids_extra_fields_and_unknown_collection() -> None:
    """Extra fields and unknown collections fail closed."""
    with pytest.raises(ValidationError):
        QdrantDocumentPayload.model_validate(_make_payload(unexpected_field="nope"))

    with pytest.raises(ValueError, match="Unknown collection"):
        validate_payload_for_collection("nonexistent", _make_payload())


def test_build_acl_filter_fail_closed() -> None:
    """Empty tenant_id or empty allowed_access_levels raises ValueError."""
    with pytest.raises(ValueError, match="tenant_id"):
        build_acl_filter("", ["public"])

    with pytest.raises(ValueError, match="tenant_id"):
        build_acl_filter("   ", ["public"])

    with pytest.raises(ValueError, match="allowed_access_levels"):
        build_acl_filter("tenant-alpha", [])

    flt = build_acl_filter("tenant-alpha", ["public", "internal"], ["trusted_internal"])
    assert isinstance(flt, Filter)
    assert len(flt.must) == 3


def test_assert_can_delete_legal_hold() -> None:
    """assert_can_delete raises PermissionError when legal_hold=True."""
    assert_can_delete(legal_hold=False, doc_id="doc-1")
    with pytest.raises(PermissionError, match="legal hold"):
        assert_can_delete(legal_hold=True, doc_id="doc-1")


def test_pii_detection_in_text_content() -> None:
    """Test PII detection in text content."""
    # Test email detection
    with pytest.raises(ValueError, match="Unredacted PII detected in text_content"):
        validate_payload_for_collection(
            "support_policies",
            _make_payload(pii_redacted=True),
            text_content="Contact us at support@example.com for help.",
        )
    
    # Test SSN detection
    with pytest.raises(ValueError, match="Unredacted PII detected in text_content"):
        validate_payload_for_collection(
            "sales_playbooks",
            _make_payload(pii_redacted=True),
            text_content="Please reference SSN 123-45-6789 for your records.",
        )
    
    # Test credit card detection
    with pytest.raises(ValueError, match="Unredacted PII detected in text_content"):
        validate_payload_for_collection(
            "brand_guidelines",
            _make_payload(pii_redacted=True),
            text_content="Your card number is 123456789012345.",
        )
    
    # Test valid content (no PII) should pass
    payload = validate_payload_for_collection(
        "support_policies",
        _make_payload(pii_redacted=True),
        text_content="Customer requested refund for order #1042.",
    )
    assert payload is not None
    
    # Test empty text_content should pass
    payload = validate_payload_for_collection(
        "brand_guidelines",
        _make_payload(pii_redacted=True),
        text_content="",
    )
    assert payload is not None
