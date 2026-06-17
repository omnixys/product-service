from __future__ import annotations

from typing import Protocol
from uuid import UUID

from src.domain.entities.product import Product
from src.domain.repositories.page import Page


class ProductRepository(
    Protocol,
):
    async def create(
        self,
        product: Product,
    ) -> Product: ...

    async def update(
        self,
        product: Product,
    ) -> Product: ...

    async def delete(
        self,
        organization_id: UUID,
        product_id: UUID,
    ) -> None: ...

    async def find_by_id(
        self,
        organization_id: UUID,
        product_id: UUID,
    ) -> Product | None: ...

    async def find_by_sku(
        self,
        organization_id: UUID,
        sku: str,
    ) -> Product | None: ...

    async def find_all(
        self,
        organization_id: UUID,
        *,
        page: int,
        size: int,
    ) -> Page[Product]: ...

    async def find_by_brand(
        self,
        organization_id: UUID,
        brand: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]: ...

    async def find_by_category(
        self,
        organization_id: UUID,
        category: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]: ...

    async def exists_by_slug(
        self,
        organization_id: UUID,
        slug: str,
    ) -> bool: ...

    async def exists_by_sku(
        self,
        organization_id: UUID,
        sku: str,
    ) -> bool: ...
    