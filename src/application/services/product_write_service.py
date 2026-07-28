from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from omnixys_outbox import OutboxRepository
from structlog import get_logger

from src.application.dto.create_product_dto import CreateProductDto
from src.application.dto.update_product_dto import UpdateProductDto
from src.domain.entities.product import Product
from src.domain.exceptions.duplicate_sku_error import DuplicateSkuError
from src.domain.exceptions.duplicate_slug_error import DuplicateSlugError
from src.domain.exceptions.product_not_found_error import ProductNotFoundError
from src.domain.repositories.product_repository import ProductRepository

if TYPE_CHECKING:
    from src.domain.events.domain_event import DomainEvent


class ProductWriteService:
    def __init__(
        self,
        repository: ProductRepository,
        outbox_repository: OutboxRepository,
    ) -> None:
        self._repository = repository
        self._outbox_repository = outbox_repository

        self._logger = get_logger(self.__class__.__name__)

    async def create_product(
        self,
        dto: CreateProductDto,
    ) -> Product:
        self._logger.info(
            "creating_product",
            sku=dto.sku,
        )

        if await self._repository.exists_by_sku(
            dto.organization_id,
            dto.sku,
        ):
            raise DuplicateSkuError(
                dto.sku,
            )

        if await self._repository.exists_by_slug(
            dto.organization_id,
            dto.slug,
        ):
            raise DuplicateSlugError(
                dto.slug,
            )

        product = Product.create(
            organization_id=dto.organization_id,
            sku=dto.sku,
            name=dto.name,
            slug=dto.slug,
            description=dto.description,
            brand=dto.brand,
            category=dto.category,
            image_url=dto.image_url,
            gallery_urls=dto.gallery_urls,
            active=dto.active,
            weight=dto.weight,
            width=dto.width,
            height=dto.height,
            length=dto.length,
        )

        created = await self._repository.create(
            product,
        )

        await self._publish_events(product.pull_events(), aggregate_type="Product")
        self._logger.info("product_created", product_id=str(created.id))
        return created

    async def update_product(self, dto: UpdateProductDto) -> Product:
        product = await self._repository.find_by_id(dto.organization_id, dto.product_id)
        if product is None:
            raise ProductNotFoundError(dto.product_id)

        product.update(
            name=dto.name,
            description=dto.description,
            brand=dto.brand,
            category=dto.category,
            image_url=dto.image_url,
            gallery_urls=dto.gallery_urls,
            active=dto.active,
            weight=dto.weight,
            width=dto.width,
            height=dto.height,
            length=dto.length,
        )

        updated = await self._repository.update(product)
        await self._publish_events(product.pull_events(), aggregate_type="Product")
        self._logger.info("product_updated", product_id=str(updated.id))
        return updated

    async def delete_product(self, organization_id: UUID, product_id: UUID) -> None:
        product = await self._repository.find_by_id(organization_id, product_id)
        if product is None:
            raise ProductNotFoundError(product_id)

        product.mark_deleted()
        await self._repository.delete(organization_id, product_id)
        await self._publish_events(product.pull_events(), aggregate_type="Product")
        self._logger.info("product_deleted", product_id=str(product_id))

    async def _publish_events(self, events: list[DomainEvent], aggregate_type: str) -> None:
        for event in events:
            topic = event.event_type.split(".")[0]
            await self._outbox_repository.add_event(
                aggregate_type=aggregate_type,
                aggregate_id=event.aggregate_id,
                event_type=event.event_type,
                topic=topic,
                payload=event.payload(),
                correlation_id=event.correlation_id,
            )
