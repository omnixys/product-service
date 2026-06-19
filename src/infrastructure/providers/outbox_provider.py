from __future__ import annotations

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.kafka.interfaces.event_producer import EventProducer
from src.infrastructure.outbox.mapper.outbox_message_mapper import (
    OutboxMessageMapper,
)
from src.infrastructure.outbox.processors.outbox_processor import (
    OutboxProcessor,
)
from src.infrastructure.outbox.repositories.outbox_repository import (
    OutboxRepository,
)


class OutboxProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def outbox_message_mapper(self) -> OutboxMessageMapper:
        return OutboxMessageMapper()

    @provide
    def outbox_repository(
        self,
        session: AsyncSession,
        mapper: OutboxMessageMapper,
    ) -> OutboxRepository:
        return OutboxRepository(
            session,
            mapper,
        )

    @provide
    def outbox_processor(
        self,
        repository: OutboxRepository,
        producer: EventProducer,
    ) -> OutboxProcessor:
        return OutboxProcessor(
            repository,
            producer,
        )
