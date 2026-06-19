from __future__ import annotations

from dishka import Provider, Scope, provide

from src.application.services.product_read_service import (
    ProductReadService,
)
from src.application.services.product_write_service import (
    ProductWriteService,
)
from src.domain.repositories.product_repository import (
    ProductRepository,
)
from src.infrastructure.outbox.repositories.outbox_repository import (
    OutboxRepository,
)


class ServiceProvider(
    Provider,
):
    scope = Scope.REQUEST

    @provide
    def product_read_service(
        self,
        repository: ProductRepository,
    ) -> ProductReadService:
        return ProductReadService(
            repository,
        )

    @provide
    def product_write_service(
        self,
        repository: ProductRepository,
        outbox_repository: OutboxRepository,
    ) -> ProductWriteService:
        return ProductWriteService(
            repository,
            outbox_repository,
        )
