from __future__ import annotations

import uuid
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.product import Product
from src.infrastructure.database.repositories.sqlalchemy_product_repository import (
    SqlAlchemyProductRepository,
)

tenant_a = str(uuid4())
tenant_b = str(uuid4())

organization_id = str(uuid.uuid4())

@pytest.mark.asyncio
async def test_create_and_find_product(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-001",
        name="MacBook Pro",
        slug="macbook-pro",
    )

    created = await repository.create(
        product,
    )

    await session.commit()

    loaded = await repository.find_by_id(
        organization_id=organization_id,
        product_id=created.id,
    )

    assert loaded is not None
    assert loaded.id == created.id
    assert loaded.sku == "SKU-001"
    assert loaded.slug == "macbook-pro"


@pytest.mark.asyncio
async def test_exists_by_sku(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-002",
        name="Mac Mini",
        slug="mac-mini",
    )

    await repository.create(
        product,
    )

    await session.commit()

    assert (
        await repository.exists_by_sku(
            organization_id=organization_id,
            sku="SKU-002",
        )
        is True
    )

    assert (
        await repository.exists_by_sku(
            organization_id=organization_id,
            sku="unknown",
        )
        is False
    )


@pytest.mark.asyncio
async def test_exists_by_slug(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-003",
        name="Mac Studio",
        slug="mac-studio",
    )

    await repository.create(
        product,
    )

    await session.commit()

    assert (
        await repository.exists_by_slug(
            organization_id=organization_id,
            slug="mac-studio",
        )
        is True
    )

    assert (
        await repository.exists_by_slug(
            organization_id=organization_id,
            slug="unknown",
        )
        is False
    )


@pytest.mark.asyncio
async def test_update_product(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-004",
        name="MacBook Pro",
        slug="macbook-pro-2",
    )

    created = await repository.create(
        product,
    )

    await session.commit()

    created.update(
        name="MacBook Pro M5",
    )

    updated = await repository.update(
        created,
    )

    await session.commit()

    assert updated.name == "MacBook Pro M5"


@pytest.mark.asyncio
async def test_delete_product(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=organization_id,
        sku="SKU-005",
        name="MacBook Air",
        slug="macbook-air",
    )

    created = await repository.create(
        product,
    )

    await session.commit()

    await repository.delete(
        organization_id=organization_id,
        product_id=created.id,
    )

    await session.commit()

    loaded = await repository.find_by_id(
        organization_id=organization_id,
        product_id=created.id,
    )

    assert loaded is None


@pytest.mark.asyncio
async def test_multi_tenant_isolation(
    session: AsyncSession,
) -> None:
    repository = SqlAlchemyProductRepository(
        session,
    )

    product = Product.create(
        organization_id=tenant_a,
        sku="SKU-006",
        name="MacBook",
        slug="macbook",
    )

    created = await repository.create(
        product,
    )

    await session.commit()

    loaded = await repository.find_by_id(
        organization_id=tenant_b,
        product_id=created.id,
    )

    assert loaded is None