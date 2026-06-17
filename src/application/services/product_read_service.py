from __future__ import annotations

from uuid import UUID

from structlog.stdlib import BoundLogger

from src.domain.entities.product import Product
from src.domain.exceptions.product_not_found_error import (
    ProductNotFoundError,
)
from src.domain.repositories.page import Page
from src.domain.repositories.product_repository import (
    ProductRepository,
)
from src.infrastructure.logging.config import (
    get_logger,
)


class ProductReadService:
    def __init__(
        self,
        repository: ProductRepository,
    ) -> None:
        self._repository = repository

        self._logger: BoundLogger = (
            get_logger(
                self.__class__.__name__,
            )
        )

    async def get_product(
        self,
        organization_id: UUID,
        product_id: UUID,
    ) -> Product:
        product = await self._repository.find_by_id(
            organization_id,
            product_id,
        )

        if product is None:
            raise ProductNotFoundError(
                product_id,
            )

        return product

    async def get_product_by_sku(
        self,
        organization_id: UUID,
        sku: str,
    ) -> Product:
        product = await self._repository.find_by_sku(
            organization_id,
            sku,
        )

        if product is None:
            raise ProductNotFoundError(
                sku,
            )

        return product

    async def get_products(
        self,
        organization_id: UUID,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._repository.find_all(
            organization_id,
            page=page,
            size=size,
        )

    async def get_products_by_brand(
        self,
        organization_id: UUID,
        brand: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._repository.find_by_brand(
            organization_id,
            brand,
            page=page,
            size=size,
        )

    async def get_products_by_category(
        self,
        organization_id: UUID,
        category: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._repository.find_by_category(
            organization_id,
            category,
            page=page,
            size=size,
        )