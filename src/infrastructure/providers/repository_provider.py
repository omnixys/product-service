from __future__ import annotations

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from src.domain.repositories.product_repository import (
    ProductRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_product_repository import (
    SqlAlchemyProductRepository,
)


class RepositoryProvider(
    Provider,
):
    scope = Scope.REQUEST

    @provide
    def product_repository(
        self,
        session: AsyncSession,
    ) -> ProductRepository:
        return SqlAlchemyProductRepository(
            session,
        )