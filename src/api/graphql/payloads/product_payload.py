from __future__ import annotations

from datetime import datetime
from uuid import UUID

import strawberry

from src.api.graphql.payloads.product_attribute_payload import (
    ProductAttributePayload,
)


@strawberry.type
class ProductPayload:
    id: UUID

    organization_id: UUID

    sku: str

    name: str

    slug: str

    description: str | None

    brand: str | None

    category: str | None

    image_url: str | None

    gallery_urls: list[str]

    active: bool

    weight: float | None

    width: float | None

    height: float | None

    length: float | None

    version: int

    created_at: datetime

    updated_at: datetime

    attributes: list[ProductAttributePayload]
