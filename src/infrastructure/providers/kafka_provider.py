from __future__ import annotations

from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide

from src.config.settings import Settings
from src.infrastructure.kafka.interfaces.event_producer import EventProducer
from src.infrastructure.kafka.interfaces.event_serializer import EventSerializer
from src.infrastructure.kafka.mapper.domain_event_mapper import (
    DomainEventKafkaMapper,
)
from src.infrastructure.kafka.producer.aiokafka_event_producer import (
    AioKafkaEventProducer,
)
from src.infrastructure.kafka.producer.json_event_serializer import (
    JsonEventSerializer,
)


class KafkaProvider(Provider):
    scope = Scope.APP

    @provide
    def event_mapper(self) -> DomainEventKafkaMapper:
        return DomainEventKafkaMapper()

    @provide
    def event_serializer(self) -> EventSerializer:
        return JsonEventSerializer()

    @provide
    async def event_producer(
        self,
        settings: Settings,
        mapper: DomainEventKafkaMapper,
        serializer: EventSerializer,
    ) -> AsyncIterator[EventProducer]:
        producer = AioKafkaEventProducer(
            settings=settings,
            mapper=mapper,
            serializer=serializer,
        )

        try:
            yield producer
        finally:
            await producer.stop()
