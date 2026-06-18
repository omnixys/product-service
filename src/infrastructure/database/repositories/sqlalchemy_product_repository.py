from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.entities.product import Product
from src.domain.repositories.page import Page
from src.domain.repositories.product_repository import ProductRepository
from src.infrastructure.database.mapper.product_mapper import ProductMapper
from src.infrastructure.database.models.product_model import ProductModel


class SqlAlchemyProductRepository(ProductRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _base_query(self) -> Select[tuple[ProductModel]]:
        return select(ProductModel).options(
            selectinload(ProductModel.attributes),
        )

    async def create(self, product: Product) -> Product:
        model = ProductMapper.to_model(product)

        self._session.add(model)

        await self._session.flush()
        await self._session.refresh(model)

        statement = (
            self._base_query()
            .where(
                ProductModel.id == model.id,
            )
        )
        
        result = await self._session.execute(
            statement,
        )
        
        created_model = result.scalar_one()
        
        return ProductMapper.to_domain(
            created_model,
        )

    async def update(self, product: Product) -> Product:
        model = await self._get_model(
            organization_id=product.organization_id,
            product_id=product.id,
        )

        model.name = product.name
        model.description = product.description
        model.brand = product.brand
        model.category = product.category
        model.image_url = product.image_url
        model.gallery_urls = product.gallery_urls
        model.active = product.active
        model.weight = product.weight
        model.width = product.width
        model.height = product.height
        model.length = product.length

        await self._session.flush()
        await self._session.refresh(model)

        return ProductMapper.to_domain(model)

    async def delete(
        self,
        organization_id: UUID,
        product_id: UUID,
    ) -> None:
        model = await self._get_model(
            organization_id=organization_id,
            product_id=product_id,
        )

        await self._session.delete(model)
        await self._session.flush()

    async def find_by_id(
        self,
        organization_id: UUID,
        product_id: UUID,
    ) -> Product | None:
        statement = self._base_query().where(
            ProductModel.organization_id == organization_id,
            ProductModel.id == product_id,
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return ProductMapper.to_domain(model)

    async def find_by_sku(
        self,
        organization_id: UUID,
        sku: str,
    ) -> Product | None:
        statement = self._base_query().where(
            ProductModel.organization_id == organization_id,
            ProductModel.sku == sku,
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return ProductMapper.to_domain(model)

    async def exists_by_sku(
        self,
        organization_id: UUID,
        sku: str,
    ) -> bool:
        statement = (
            select(ProductModel.id)
            .where(
                ProductModel.organization_id == organization_id,
                ProductModel.sku == sku,
            )
            .limit(1)
        )

        result = await self._session.execute(statement)

        return result.scalar_one_or_none() is not None

    async def exists_by_slug(
        self,
        organization_id: UUID,
        slug: str,
    ) -> bool:
        statement = (
            select(ProductModel.id)
            .where(
                ProductModel.organization_id == organization_id,
                ProductModel.slug == slug,
            )
            .limit(1)
        )

        result = await self._session.execute(statement)

        return result.scalar_one_or_none() is not None

    async def find_all(
        self,
        organization_id: UUID,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._find_page(
            organization_id=organization_id,
            page=page,
            size=size,
        )

    async def find_by_brand(
        self,
        organization_id: UUID,
        brand: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._find_page(
            organization_id=organization_id,
            page=page,
            size=size,
            brand=brand,
        )

    async def find_by_category(
        self,
        organization_id: UUID,
        category: str,
        *,
        page: int,
        size: int,
    ) -> Page[Product]:
        return await self._find_page(
            organization_id=organization_id,
            page=page,
            size=size,
            category=category,
        )

    async def _find_page(
        self,
        organization_id: UUID,
        *,
        page: int,
        size: int,
        brand: str | None = None,
        category: str | None = None,
    ) -> Page[Product]:
        offset = max(page - 1, 0) * size

        filters = [ProductModel.organization_id == organization_id]

        if brand is not None:
            filters.append(ProductModel.brand == brand)

        if category is not None:
            filters.append(ProductModel.category == category)

        count_statement = select(func.count()).select_from(ProductModel).where(*filters)

        total_result = await self._session.execute(count_statement)
        total = int(total_result.scalar_one())

        items_statement = (
            self._base_query()
            .where(*filters)
            .order_by(ProductModel.created_at.desc())
            .offset(offset)
            .limit(size)
        )

        items_result = await self._session.execute(items_statement)
        models = list(items_result.scalars().all())

        return Page(
            items=[ProductMapper.to_domain(model) for model in models],
            total=total,
            page=page,
            size=size,
            has_next=offset + size < total,
        )

    async def _get_model(
        self,
        *,
        organization_id: UUID,
        product_id: UUID,
    ) -> ProductModel:
        statement = self._base_query().where(
            ProductModel.organization_id == organization_id,
            ProductModel.id == product_id,
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        if model is None:
            raise LookupError(f"Product [{product_id}] was not found.")

        return model