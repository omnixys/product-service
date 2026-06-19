from __future__ import annotations

import uuid

from src.domain.entities.product import Product
from src.domain.events.product_created_event import (
    ProductCreatedEvent,
)
from src.domain.events.product_deleted_event import (
    ProductDeletedEvent,
)
from src.domain.events.product_updated_event import (
    ProductUpdatedEvent,
)

organization_id = str(uuid.uuid4())

def test_create_product() -> None:
    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    assert product.organization_id == organization_id

    assert product.sku == "SKU-001"

    assert product.name == "MacBook Pro"

    assert product.slug == "macbook-pro"

    assert product.id is not None

    assert product.created_at is not None

    assert product.updated_at is not None


def test_create_product_creates_event() -> None:
    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    events = product.pull_events()

    assert len(events) == 1

    assert isinstance(
        events[0],
        ProductCreatedEvent,
    )


def test_pull_events_clears_event_list() -> None:
    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    events = product.pull_events()

    assert len(events) == 1

    assert len(product.pull_events()) == 0


def test_update_product() -> None:
    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    product.pull_events()

    product.update(
        name="MacBook Pro M5",
        brand="Apple",
    )

    assert product.name == "MacBook Pro M5"

    assert product.brand == "Apple"

    events = product.pull_events()

    assert len(events) == 1

    assert isinstance(
        events[0],
        ProductUpdatedEvent,
    )


def test_mark_deleted_creates_event() -> None:
    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    product.pull_events()

    product.mark_deleted()

    events = product.pull_events()

    assert len(events) == 1

    assert isinstance(
        events[0],
        ProductDeletedEvent,
    )