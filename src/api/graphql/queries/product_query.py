from __future__ import annotations

from uuid import UUID

import strawberry
from dishka_strawberry.fastapi import FromDishka, inject

from src.api.graphql.mapper.graphql_product_mapper import (
    GraphQlProductMapper,
)
from src.api.graphql.payloads.paged_product_payload import (
    PagedProductPayload,
)
from src.api.graphql.payloads.product_payload import (
    ProductPayload,
)
from src.application.services.product_read_service import (
    ProductReadService,
)
from src.infrastructure.auth.permissions import (
    require_organization,
)


@strawberry.type
class ProductQuery:
    @strawberry.field
    @inject
    async def product(
        self,
        product_id: UUID,
        service: FromDishka[ProductReadService],
    ) -> ProductPayload:
        product = await service.get_product(
            organization_id=require_organization(),
            product_id=product_id,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.field
    @inject
    async def product_by_sku(
        self,
        sku: str,
        service: FromDishka[ProductReadService],
    ) -> ProductPayload:
        product = await service.get_product_by_sku(
            organization_id=require_organization(),
            sku=sku,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.field
    @inject
    async def products(
        self,
        service: FromDishka[ProductReadService],
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        products = await service.get_products(
            organization_id=require_organization(),
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )

    @strawberry.field
    @inject
    async def products_by_brand(
        self,
        brand: str,
        service: FromDishka[ProductReadService],
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        products = await service.get_products_by_brand(
            organization_id=require_organization(),
            brand=brand,
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )

    @strawberry.field
    @inject
    async def products_by_category(
        self,
        category: str,
        service: FromDishka[ProductReadService],
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        products = await service.get_products_by_category(
            organization_id=require_organization(),
            category=category,
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )
