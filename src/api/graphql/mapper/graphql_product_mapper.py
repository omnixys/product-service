from __future__ import annotations

from uuid import UUID

from src.api.graphql.inputs.create_product_input import (
    CreateProductInput,
)
from src.api.graphql.inputs.update_product_input import (
    UpdateProductInput,
)
from src.api.graphql.payloads.paged_product_payload import (
    PagedProductPayload,
)
from src.api.graphql.payloads.product_attribute_payload import (
    ProductAttributePayload,
)
from src.api.graphql.payloads.product_payload import (
    ProductPayload,
)
from src.application.dto.create_product_dto import (
    CreateProductDto,
)
from src.application.dto.update_product_dto import (
    UpdateProductDto,
)
from src.domain.entities.product import Product
from src.domain.entities.product_attribute import (
    ProductAttribute,
)
from src.domain.repositories.page import Page


class GraphQlProductMapper:
    @staticmethod
    def to_create_product_dto(
        organization_id: UUID,
        input_data: CreateProductInput,
    ) -> CreateProductDto:
        return CreateProductDto(
            organization_id=organization_id,
            sku=input_data.sku,
            name=input_data.name,
            slug=input_data.slug,
            description=input_data.description,
            brand=input_data.brand,
            category=input_data.category,
            image_url=input_data.image_url,
            gallery_urls=input_data.gallery_urls,
            active=input_data.active,
            weight=input_data.weight,
            width=input_data.width,
            height=input_data.height,
            length=input_data.length,
        )

    @staticmethod
    def to_update_product_dto(
        organization_id: UUID,
        input_data: UpdateProductInput,
    ) -> UpdateProductDto:
        return UpdateProductDto(
            organization_id=organization_id,
            product_id=input_data.product_id,
            name=input_data.name,
            description=input_data.description,
            brand=input_data.brand,
            category=input_data.category,
            image_url=input_data.image_url,
            gallery_urls=input_data.gallery_urls,
            active=input_data.active,
            weight=input_data.weight,
            width=input_data.width,
            height=input_data.height,
            length=input_data.length,
        )

    @staticmethod
    def to_product_attribute_payload(
        attribute: ProductAttribute,
    ) -> ProductAttributePayload:
        return ProductAttributePayload(
            id=attribute.id,
            product_id=attribute.product_id,
            organization_id=attribute.organization_id,
            name=attribute.name,
            value=attribute.value,
            created_at=attribute.created_at,
            updated_at=attribute.updated_at,
        )

    @classmethod
    def to_product_payload(
        cls,
        product: Product,
    ) -> ProductPayload:
        return ProductPayload(
            id=product.id,
            organization_id=product.organization_id,
            sku=product.sku,
            name=product.name,
            slug=product.slug,
            description=product.description,
            brand=product.brand,
            category=product.category,
            image_url=product.image_url,
            gallery_urls=product.gallery_urls,
            active=product.active,
            weight=product.weight,
            width=product.width,
            height=product.height,
            length=product.length,
            version=product.version,
            created_at=product.created_at,
            updated_at=product.updated_at,
            attributes=[
                cls.to_product_attribute_payload(
                    attribute,
                )
                for attribute in product.attributes
            ],
        )

    @classmethod
    def to_paged_product_payload(
        cls,
        page: Page[Product],
    ) -> PagedProductPayload:
        return PagedProductPayload(
            items=[
                cls.to_product_payload(
                    product,
                )
                for product in page.items
            ],
            total=page.total,
            page=page.page,
            size=page.size,
            has_next=page.has_next,
        )
