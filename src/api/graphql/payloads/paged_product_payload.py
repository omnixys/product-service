from __future__ import annotations

import strawberry

from src.api.graphql.payloads.product_payload import (
    ProductPayload,
)


@strawberry.type
class PagedProductPayload:
    items: list[ProductPayload]

    total: int

    page: int

    size: int

    has_next: bool
