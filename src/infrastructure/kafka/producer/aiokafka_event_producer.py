from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Protocol, cast

from aiokafka import AIOKafkaProducer  # type: ignore[import-untyped]

from src.config.settings import Settings
from src.domain.events.domain_event import DomainEvent
from src.infrastructure.kafka.interfaces.event_producer import EventProducer
from src.infrastructure.kafka.interfaces.event_serializer import EventSerializer
from src.infrastructure.kafka.mapper.domain_event_mapper import (
    DomainEventKafkaMapper,
)
from src.infrastructure.logging.config import get_logger
from src.infrastructure.observability.metrics import (
    KAFKA_PUBLISH_FAILURES_TOTAL,
    KAFKA_PUBLISH_TOTAL,
)
from src.infrastructure.observability.tracing import instrument_aiokafka


class KafkaProducerClient(Protocol):
    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def send_and_wait(
        self,
        topic: str,
        value: bytes,
        key: bytes | None = None,
    ) -> object: ...


class AioKafkaEventProducer(EventProducer):
    def __init__(
        self,
        *,
        settings: Settings,
        mapper: DomainEventKafkaMapper,
        serializer: EventSerializer,
        producer_factory: Callable[[], KafkaProducerClient] | None = None,
    ) -> None:
        self._settings = settings
        self._mapper = mapper
        self._serializer = serializer
        self._producer_factory = producer_factory or self._create_producer
        self._producer: KafkaProducerClient | None = None
        self._logger = get_logger(
            self.__class__.__name__,
        )

    async def start(self) -> None:
        if self._producer is not None:
            return

        instrument_aiokafka()

        producer = self._producer_factory()
        await producer.start()

        self._producer = producer
        self._logger.info(
            "kafka_producer_started",
        )

    async def stop(self) -> None:
        if self._producer is None:
            return

        await self._producer.stop()
        self._producer = None
        self._logger.info(
            "kafka_producer_stopped",
        )

    async def publish(
        self,
        event: DomainEvent,
    ) -> None:
        message = self._mapper.to_message(
            event,
        )

        await self.publish_raw(
            topic=message.topic,
            event_type=message.event_type,
            key=message.key,
            payload=message.to_dict(),
        )

    async def publish_raw(
        self,
        *,
        topic: str,
        event_type: str,
        key: str,
        payload: Mapping[str, object],
    ) -> None:
        if self._producer is None:
            await self.start()

        if self._producer is None:
            raise RuntimeError(
                "Kafka producer has not been started.",
            )

        value = self._serializer.serialize(
            payload,
        )
        encoded_key = key.encode(
            "utf-8",
        )

        try:
            await self._producer.send_and_wait(
                topic=topic,
                value=value,
                key=encoded_key,
            )
        except Exception:
            KAFKA_PUBLISH_FAILURES_TOTAL.labels(
                topic=topic,
                event_type=event_type,
            ).inc()
            self._logger.exception(
                "kafka_event_publish_failed",
                event_type=event_type,
                topic=topic,
            )
            raise

        KAFKA_PUBLISH_TOTAL.labels(
            topic=topic,
            event_type=event_type,
        ).inc()
        self._logger.info(
            "kafka_event_published",
            event_type=event_type,
            topic=topic,
        )

    def _create_producer(self) -> KafkaProducerClient:
        bootstrap_servers = self._bootstrap_servers()

        return cast(
            KafkaProducerClient,
            AIOKafkaProducer(
                bootstrap_servers=bootstrap_servers,
            ),
        )

    def _bootstrap_servers(self) -> Sequence[str]:
        return [
            server.strip()
            for server in self._settings.kafka_bootstrap_servers.split(
                ",",
            )
            if server.strip()
        ]
