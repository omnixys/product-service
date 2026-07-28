from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(
    slots=True,
    kw_only=True,
)
class UpdateProductDto:
    organization_id: UUID

    product_id: UUID

    name: str | None = None

    description: str | None = None

    brand: str | None = None

    category: str | None = None

    image_url: str | None = None

    gallery_urls: list[str] | None = None

    active: bool | None = None

    weight: float | None = None

    width: float | None = None

    height: float | None = None

    length: float | None = None
