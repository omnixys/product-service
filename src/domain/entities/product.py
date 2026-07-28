from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from src.domain.entities.product_attribute import (
    ProductAttribute,
)
from src.domain.events.domain_event import DomainEvent
from src.domain.events.product_created_event import (
    ProductCreatedEvent,
)
from src.domain.events.product_deleted_event import (
    ProductDeletedEvent,
)
from src.domain.events.product_updated_event import (
    ProductUpdatedEvent,
)


@dataclass(
    slots=True,
    kw_only=True,
)
class Product:
    id: UUID

    organization_id: UUID

    sku: str

    name: str

    slug: str

    description: str | None = None

    brand: str | None = None

    category: str | None = None

    image_url: str | None = None

    gallery_urls: list[str] = field(
        default_factory=list,
    )

    active: bool = True

    weight: float | None = None

    width: float | None = None

    height: float | None = None

    length: float | None = None

    version: int = 1

    created_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC,
        ),
    )

    updated_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC,
        ),
    )

    attributes: list[ProductAttribute] = field(
        default_factory=list,
    )

    _events: list[DomainEvent] = field(
        default_factory=list,
        repr=False,
    )

    @classmethod
    def create(
        cls,
        *,
        organization_id: UUID,
        sku: str,
        name: str,
        slug: str,
        description: str | None = None,
        brand: str | None = None,
        category: str | None = None,
        image_url: str | None = None,
        gallery_urls: list[str] | None = None,
        active: bool = True,
        weight: float | None = None,
        width: float | None = None,
        height: float | None = None,
        length: float | None = None,
    ) -> Product:
        product = cls(
            id=uuid.uuid7(),
            organization_id=organization_id,
            sku=sku,
            name=name,
            slug=slug,
            description=description,
            brand=brand,
            category=category,
            image_url=image_url,
            gallery_urls=gallery_urls or [],
            active=active,
            weight=weight,
            width=width,
            height=height,
            length=length,
        )

        product._events.append(
            ProductCreatedEvent(
                product_id=product.id,
                organization_id=organization_id,
                aggregate_id=product.id,
            ),
        )

        return product

    def update(
        self,
        *,
        name: str | None = None,
        description: str | None = None,
        brand: str | None = None,
        category: str | None = None,
        image_url: str | None = None,
        gallery_urls: list[str] | None = None,
        active: bool | None = None,
        weight: float | None = None,
        width: float | None = None,
        height: float | None = None,
        length: float | None = None,
    ) -> None:
        if name is not None:
            self.name = name

        if description is not None:
            self.description = description

        if brand is not None:
            self.brand = brand

        if category is not None:
            self.category = category

        if image_url is not None:
            self.image_url = image_url

        if gallery_urls is not None:
            self.gallery_urls = gallery_urls

        if active is not None:
            self.active = active

        if weight is not None:
            self.weight = weight

        if width is not None:
            self.width = width

        if height is not None:
            self.height = height

        if length is not None:
            self.length = length

        self.updated_at = datetime.now(
            UTC,
        )

        self._events.append(
            ProductUpdatedEvent(
                product_id=self.id,
                organization_id=self.organization_id,
                aggregate_id=self.id,
            ),
        )

    def mark_deleted(
        self,
    ) -> None:
        self._events.append(
            ProductDeletedEvent(
                product_id=self.id,
                organization_id=self.organization_id,
                aggregate_id=self.id,
            ),
        )

    def pull_events(
        self,
    ) -> list[DomainEvent]:
        events = self._events.copy()

        self._events.clear()

        return events
