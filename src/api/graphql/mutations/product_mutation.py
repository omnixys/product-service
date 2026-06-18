from __future__ import annotations

from uuid import UUID

import strawberry

from src.api.graphql.inputs.create_product_input import (
    CreateProductInput,
)
from src.api.graphql.inputs.update_product_input import (
    UpdateProductInput,
)
from src.api.graphql.mapper.graphql_product_mapper import (
    GraphQlProductMapper,
)
from src.api.graphql.payloads.product_payload import (
    ProductPayload,
)
from src.application.services.product_write_service import (
    ProductWriteService,
)
from src.infrastructure.auth.graphql_context import (
    GraphQlContext,
)


@strawberry.type
class ProductMutation:
    @strawberry.mutation
    async def create_product(
        self,
        info: strawberry.Info[GraphQlContext],
        input_data: CreateProductInput,
    ) -> ProductPayload:
        service: ProductWriteService = info.context.product_write_service

        dto = GraphQlProductMapper.to_create_product_dto(
            organization_id=info.context.organization_id,
            input_data=input_data,
        )

        product = await service.create_product(
            dto,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.mutation
    async def update_product(
        self,
        info: strawberry.Info[GraphQlContext],
        input_data: UpdateProductInput,
    ) -> ProductPayload:
        service: ProductWriteService = info.context.product_write_service

        dto = GraphQlProductMapper.to_update_product_dto(
            organization_id=info.context.organization_id,
            input_data=input_data,
        )

        product = await service.update_product(
            dto,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.mutation
    async def delete_product(
        self,
        info: strawberry.Info[GraphQlContext],
        product_id: UUID,
    ) -> bool:
        service: ProductWriteService = info.context.product_write_service

        await service.delete_product(
            organization_id=info.context.organization_id,
            product_id=product_id,
        )

        return True