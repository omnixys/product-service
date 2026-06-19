from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest

from src.application.services.product_read_service import (
    ProductReadService,
)
from src.domain.entities.product import Product
from src.domain.exceptions.product_not_found_error import (
    ProductNotFoundError,
)
from src.domain.repositories.page import Page
from src.domain.repositories.product_repository import (
    ProductRepository,
)

organization_id = str(uuid.uuid4())

@pytest.mark.asyncio
async def test_get_product() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    repository.find_by_id.return_value = product

    service = ProductReadService(
        repository,
    )

    result = await service.get_product(
        "omnixys",
        product.id,
    )

    assert result.id == product.id


@pytest.mark.asyncio
async def test_get_product_not_found() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )

    repository.find_by_id.return_value = None

    service = ProductReadService(
        repository,
    )

    with pytest.raises(
        ProductNotFoundError,
    ):
        await service.get_product(
            "omnixys",
            uuid.uuid7(),
        )


@pytest.mark.asyncio
async def test_get_product_by_sku() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    repository.find_by_sku.return_value = product

    service = ProductReadService(
        repository,
    )

    result = await service.get_product_by_sku(
        "omnixys",
        "SKU-001",
    )

    assert result.sku == "SKU-001"


@pytest.mark.asyncio
async def test_get_products() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    page = Page(
        items=[product],
        total=1,
        page=1,
        size=20,
        has_next=False,
    )

    repository.find_all.return_value = page

    service = ProductReadService(
        repository,
    )

    result = await service.get_products(
        "omnixys",
        page=1,
        size=20,
    )

    assert result.total == 1
    assert len(result.items) == 1
