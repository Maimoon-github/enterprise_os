"""Qdrant client factory, collection bootstrapper, and ACL-enforced helpers."""

from __future__ import annotations

import os
from collections.abc import Sequence
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PayloadSchemaType, PointStruct, ScoredPoint, VectorParams

from .qdrant_acl import (
    COLLECTION_SPECS,
    AccessLevel,
    QdrantDocumentPayload,
    TaintLevel,
    build_acl_filter,
    validate_payload_for_collection,
)

QDRANT_URL = os.environ.get("QDRANT_URL", "http://127.0.0.1:16333")

PAYLOAD_INDEX_FIELDS: tuple[str, ...] = (
    "tenant_id",
    "access_level",
    "taint_level",
    "source_agent",
    "doc_id",
)


def build_qdrant_client(url: str | None = None) -> QdrantClient:
    """Build a QdrantClient from explicit url or QDRANT_URL env default."""
    target_url = url if url is not None else os.environ.get("QDRANT_URL", QDRANT_URL)
    if target_url == ":memory:":
        return QdrantClient(":memory:")
    return QdrantClient(url=target_url)


def bootstrap_collections(client: QdrantClient) -> list[str]:
    """Idempotently create canonical collections and keyword payload indexes."""
    collection_names: list[str] = []

    for spec in COLLECTION_SPECS.values():
        if not client.collection_exists(spec.name):
            client.create_collection(
                collection_name=spec.name,
                vectors_config=VectorParams(
                    size=spec.embedding_dim,
                    distance=Distance.COSINE,
                ),
            )
            for field_name in PAYLOAD_INDEX_FIELDS:
                client.create_payload_index(
                    collection_name=spec.name,
                    field_name=field_name,
                    field_schema=PayloadSchemaType.KEYWORD,
                )
        collection_names.append(spec.name)

    return collection_names


def upsert_validated_point(
    client: QdrantClient,
    collection_name: str,
    point_id: str | int,
    vector: Sequence[float],
    payload: QdrantDocumentPayload | dict[str, Any],
    *,
    is_raw_openbooks_pii: bool = False,
    is_unposted_financial_draft: bool = False,
) -> QdrantDocumentPayload:
    """Validate payload and vector dimension before upserting a point into Qdrant."""
    validated = validate_payload_for_collection(
        collection_name,
        payload,
        is_raw_openbooks_pii=is_raw_openbooks_pii,
        is_unposted_financial_draft=is_unposted_financial_draft,
    )
    spec = COLLECTION_SPECS[collection_name]
    vector_list = list(vector)
    if len(vector_list) != spec.embedding_dim:
        raise ValueError(
            f"Vector dimension mismatch for {collection_name}: "
            f"expected {spec.embedding_dim}, got {len(vector_list)}"
        )

    client.upsert(
        collection_name=collection_name,
        points=[
            PointStruct(
                id=point_id,
                vector=vector_list,
                payload=validated.model_dump(),
            )
        ],
    )
    return validated


def search_with_acl(
    client: QdrantClient,
    collection_name: str,
    query_vector: Sequence[float],
    tenant_id: str,
    allowed_access_levels: Sequence[AccessLevel],
    allowed_taint_levels: Sequence[TaintLevel] | None = None,
    limit: int = 5,
) -> list[ScoredPoint]:
    """Query Qdrant with fail-closed tenant, access_level, and optional taint_level ACL."""
    if collection_name not in COLLECTION_SPECS:
        raise ValueError(f"Unknown collection: {collection_name}")

    acl_filter = build_acl_filter(
        tenant_id=tenant_id,
        allowed_access_levels=allowed_access_levels,
        allowed_taint_levels=allowed_taint_levels,
    )
    response = client.query_points(
        collection_name=collection_name,
        query=list(query_vector),
        query_filter=acl_filter,
        limit=limit,
    )
    return response.points
