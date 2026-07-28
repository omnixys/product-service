from __future__ import annotations

import strawberry


@strawberry.input
class CreateProductInput:
    sku: str

    name: str

    slug: str

    description: str | None = None

    brand: str | None = None

    category: str | None = None

    image_url: str | None = None

    gallery_urls: list[str] = strawberry.field(
        default_factory=list,
    )

    active: bool = True

    weight: float | None = None

    width: float | None = None

    height: float | None = None

    length: float | None = None
