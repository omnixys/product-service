from __future__ import annotations

from src.domain.entities.product import Product
from src.domain.entities.product_attribute import (
    ProductAttribute,
)
from src.infrastructure.database.models.product_attribute_model import (
    ProductAttributeModel,
)
from src.infrastructure.database.models.product_model import (
    ProductModel,
)


class ProductMapper:
    @staticmethod
    def to_domain(
        model: ProductModel,
    ) -> Product:
        return Product(
            id=model.id,
            organization_id=model.organization_id,
            sku=model.sku,
            name=model.name,
            slug=model.slug,
            description=model.description,
            brand=model.brand,
            category=model.category,
            image_url=model.image_url,
            gallery_urls=model.gallery_urls,
            active=model.active,
            weight=model.weight,
            width=model.width,
            height=model.height,
            length=model.length,
            version=model.version,
            created_at=model.created_at,
            updated_at=model.updated_at,
            attributes=[
                ProductAttribute(
                    id=attribute.id,
                    product_id=attribute.product_id,
                    organization_id=attribute.organization_id,
                    name=attribute.name,
                    value=attribute.value,
                    created_at=attribute.created_at,
                    updated_at=attribute.updated_at,
                )
                for attribute in model.attributes
            ],
        )

    @staticmethod
    def to_model(
        entity: Product,
    ) -> ProductModel:
        return ProductModel(
            id=entity.id,
            organization_id=entity.organization_id,
            sku=entity.sku,
            name=entity.name,
            slug=entity.slug,
            description=entity.description,
            brand=entity.brand,
            category=entity.category,
            image_url=entity.image_url,
            gallery_urls=entity.gallery_urls,
            active=entity.active,
            weight=entity.weight,
            width=entity.width,
            height=entity.height,
            length=entity.length,
            version=entity.version,
            attributes=[
                ProductAttributeModel(
                    id=attribute.id,
                    product_id=attribute.product_id,
                    organization_id=attribute.organization_id,
                    name=attribute.name,
                    value=attribute.value,
                )
                for attribute in entity.attributes
            ],
        )
