from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest

from src.application.dto.create_product_dto import (
    CreateProductDto,
)
from src.application.dto.update_product_dto import (
    UpdateProductDto,
)
from src.application.services.product_write_service import (
    ProductWriteService,
)
from src.domain.entities.product import Product
from src.domain.exceptions.duplicate_sku_error import (
    DuplicateSkuError,
)
from src.domain.exceptions.duplicate_slug_error import (
    DuplicateSlugError,
)
from src.domain.exceptions.product_not_found_error import (
    ProductNotFoundError,
)
from src.domain.repositories.product_repository import (
    ProductRepository,
)
from src.infrastructure.outbox.repositories.outbox_repository import (
    OutboxRepository,
)

organization_id = str(uuid.uuid4())


def _outbox_repository() -> AsyncMock:
    return AsyncMock(
        spec=OutboxRepository,
    )


@pytest.mark.asyncio
async def test_create_product() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    repository.exists_by_sku.return_value = False
    repository.exists_by_slug.return_value = False

    created_product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    repository.create.return_value = created_product

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    dto = CreateProductDto(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    product = await service.create_product(
        dto,
    )

    assert product.sku == "SKU-001"

    repository.create.assert_awaited_once()
    outbox_repository.add_events.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_product_duplicate_sku() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    repository.exists_by_sku.return_value = True

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    dto = CreateProductDto(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    with pytest.raises(
        DuplicateSkuError,
    ):
        await service.create_product(
            dto,
        )


@pytest.mark.asyncio
async def test_create_product_duplicate_slug() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    repository.exists_by_sku.return_value = False
    repository.exists_by_slug.return_value = True

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    dto = CreateProductDto(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    with pytest.raises(
        DuplicateSlugError,
    ):
        await service.create_product(
            dto,
        )


@pytest.mark.asyncio
async def test_update_product() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    repository.find_by_id.return_value = product
    repository.update.return_value = product

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    dto = UpdateProductDto(
        organization_id=organization_id,
        product_id=product.id,
        name="MacBook Pro M5",
    )

    updated = await service.update_product(
        dto,
    )

    assert updated.name == "MacBook Pro M5"

    repository.update.assert_awaited_once()
    outbox_repository.add_events.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_product_not_found() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    repository.find_by_id.return_value = None

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    dto = UpdateProductDto(
        organization_id=organization_id,
        product_id=uuid.uuid7(),
    )

    with pytest.raises(
        ProductNotFoundError,
    ):
        await service.update_product(
            dto,
        )


@pytest.mark.asyncio
async def test_delete_product() -> None:
    repository = AsyncMock(
        spec=ProductRepository,
    )
    outbox_repository = _outbox_repository()

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    repository.find_by_id.return_value = product

    service = ProductWriteService(
        repository,
        outbox_repository,
    )

    await service.delete_product(
        organization_id=organization_id,
        product_id=product.id,
    )

    repository.delete.assert_awaited_once()
    outbox_repository.add_events.assert_awaited_once()
