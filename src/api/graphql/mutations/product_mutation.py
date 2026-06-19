from __future__ import annotations

from uuid import UUID

import strawberry
from dishka_strawberry.fastapi import FromDishka, inject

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
from src.infrastructure.auth.permissions import (
    require_organization,
)


@strawberry.type
class ProductMutation:
    @strawberry.mutation
    @inject
    async def create_product(
        self,
        input_data: CreateProductInput,
        service: FromDishka[ProductWriteService],
    ) -> ProductPayload:
        dto = GraphQlProductMapper.to_create_product_dto(
            organization_id=require_organization(),
            input_data=input_data,
        )

        product = await service.create_product(
            dto,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.mutation
    @inject
    async def update_product(
        self,
        input_data: UpdateProductInput,
        service: FromDishka[ProductWriteService],
    ) -> ProductPayload:
        dto = GraphQlProductMapper.to_update_product_dto(
            organization_id=require_organization(),
            input_data=input_data,
        )

        product = await service.update_product(
            dto,
        )

        return GraphQlProductMapper.to_product_payload(
            product,
        )

    @strawberry.mutation
    @inject
    async def delete_product(
        self,
        product_id: UUID,
        service: FromDishka[ProductWriteService],
    ) -> bool:
        await service.delete_product(
            organization_id=require_organization(),
            product_id=product_id,
        )

        return True
