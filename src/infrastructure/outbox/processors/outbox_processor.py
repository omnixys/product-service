from __future__ import annotations

import time

from src.infrastructure.kafka.interfaces.event_producer import EventProducer
from src.infrastructure.logging.config import get_logger
from src.infrastructure.observability.metrics import (
    OUTBOX_MESSAGES_FAILED_TOTAL,
    OUTBOX_MESSAGES_PROCESSED_TOTAL,
    OUTBOX_PROCESSING_DURATION_SECONDS,
)
from src.infrastructure.outbox.repositories.outbox_repository import (
    OutboxRepository,
)


class OutboxProcessor:
    def __init__(
        self,
        repository: OutboxRepository,
        producer: EventProducer,
    ) -> None:
        self._repository = repository
        self._producer = producer
        self._logger = get_logger(
            self.__class__.__name__,
        )

    async def process_batch(
        self,
        *,
        limit: int = 100,
        max_retries: int = 5,
    ) -> int:
        messages = await self._repository.claim_batch(
            limit=limit,
            max_retries=max_retries,
        )

        processed_count = 0

        for message in messages:
            started_at = time.perf_counter()

            try:
                await self._producer.publish_raw(
                    topic=message.event_type,
                    event_type=message.event_type,
                    key=str(
                        message.aggregate_id,
                    ),
                    payload=message.payload,
                )
                await self._repository.mark_processed(
                    message.id,
                )
            except Exception as exc:
                await self._repository.mark_failed(
                    message.id,
                    str(
                        exc,
                    ),
                )
                OUTBOX_MESSAGES_FAILED_TOTAL.labels(
                    event_type=message.event_type,
                ).inc()
                self._logger.exception(
                    "outbox_message_processing_failed",
                    message_id=str(
                        message.id,
                    ),
                    event_type=message.event_type,
                )
                continue

            duration = time.perf_counter() - started_at
            OUTBOX_PROCESSING_DURATION_SECONDS.labels(
                event_type=message.event_type,
            ).observe(
                duration,
            )
            OUTBOX_MESSAGES_PROCESSED_TOTAL.labels(
                event_type=message.event_type,
            ).inc()
            processed_count += 1

        return processed_count
