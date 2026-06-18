from __future__ import annotations

from uuid import UUID

import strawberry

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
from src.infrastructure.auth.graphql_context import (
    GraphQlContext,
)


@strawberry.type
class ProductQuery:
    @strawberry.field
    async def product(
        self,
        info: strawberry.Info[GraphQlContext],
        product_id: UUID,
    ) -> ProductPayload:
        service: ProductReadService = info.context.product_read_service

        product = await service.get_product(
            organization_id=info.context.organization_id,
            product_id=product_id,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.field
    async def product_by_sku(
        self,
        info: strawberry.Info[GraphQlContext],
        sku: str,
    ) -> ProductPayload:
        service: ProductReadService = info.context.product_read_service

        product = await service.get_product_by_sku(
            organization_id=info.context.organization_id,
            sku=sku,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.field
    async def products(
        self,
        info: strawberry.Info[GraphQlContext],
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        service: ProductReadService = info.context.product_read_service

        products = await service.get_products(
            organization_id=info.context.organization_id,
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )

    @strawberry.field
    async def products_by_brand(
        self,
        info: strawberry.Info[GraphQlContext],
        brand: str,
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        service: ProductReadService = info.context.product_read_service

        products = await service.get_products_by_brand(
            organization_id=info.context.organization_id,
            brand=brand,
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )

    @strawberry.field
    async def products_by_category(
        self,
        info: strawberry.Info[GraphQlContext],
        category: str,
        page: int = 1,
        size: int = 20,
    ) -> PagedProductPayload:
        service: ProductReadService = info.context.product_read_service

        products = await service.get_products_by_category(
            organization_id=info.context.organization_id,
            category=category,
            page=page,
            size=size,
        )

        return GraphQlProductMapper.to_paged_product_payload(
            products,
        )