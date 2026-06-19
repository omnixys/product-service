from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.events.product_created_event import ProductCreatedEvent
from src.infrastructure.outbox.mapper.outbox_message_mapper import (
    OutboxMessageMapper,
)
from src.infrastructure.outbox.models.outbox_message import OutboxMessage
from src.infrastructure.outbox.models.outbox_message_model import (
    OutboxMessageModel,
)
from src.infrastructure.outbox.models.outbox_message_state import (
    OutboxMessageState,
)
from src.infrastructure.outbox.processors.outbox_processor import (
    OutboxProcessor,
)
from src.infrastructure.outbox.repositories.outbox_repository import (
    OutboxRepository,
)


class FakeEventProducer:
    def __init__(self) -> None:
        self.published: list[tuple[str, str, str, dict[str, object]]] = []

    async def start(self) -> None:
        return None

    async def stop(self) -> None:
        return None

    async def publish(self, event: object) -> None:
        del event

    async def publish_raw(
        self,
        *,
        topic: str,
        event_type: str,
        key: str,
        payload: dict[str, object],
    ) -> None:
        self.published.append(
            (
                topic,
                event_type,
                key,
                payload,
            )
        )


def test_outbox_mapper_creates_json_payload() -> None:
    product_id = uuid4()
    organization_id = uuid4()
    event = ProductCreatedEvent(
        product_id=product_id,
        organization_id=organization_id,
    )

    model = OutboxMessageMapper().to_model(
        event=event,
        aggregate_type="Product",
        aggregate_id=product_id,
    )

    assert model.aggregate_type == "Product"
    assert model.aggregate_id == product_id
    assert model.event_type == "product.created"
    assert model.payload["event_type"] == "product.created"
    assert model.payload["data"] == {
        "product_id": str(
            product_id,
        ),
        "organization_id": str(
            organization_id,
        ),
    }


@pytest.mark.asyncio
async def test_outbox_repository_claims_and_marks_processed(
    session: AsyncSession,
) -> None:
    product_id = uuid4()
    repository = OutboxRepository(
        session,
        OutboxMessageMapper(),
    )
    event = ProductCreatedEvent(
        product_id=product_id,
        organization_id=uuid4(),
    )

    await repository.add_events(
        events=[
            event,
        ],
        aggregate_type="Product",
        aggregate_id=product_id,
    )
    await session.commit()

    claimed = await repository.claim_batch(
        limit=10,
        max_retries=5,
    )

    assert len(claimed) == 1
    assert claimed[0].state is OutboxMessageState.PROCESSING

    await repository.mark_processed(
        claimed[0].id,
    )
    await session.commit()

    result = await session.execute(
        select(
            OutboxMessageModel,
        ).where(
            OutboxMessageModel.id == claimed[0].id,
        )
    )
    model = result.scalar_one()

    assert model.state == OutboxMessageState.PROCESSED.value
    assert model.processed_at is not None


@pytest.mark.asyncio
async def test_outbox_processor_publishes_claimed_messages() -> None:
    product_id = uuid4()
    message = OutboxMessage(
        id=uuid4(),
        aggregate_type="Product",
        aggregate_id=product_id,
        event_type="product.created",
        payload={
            "event_type": "product.created",
        },
        state=OutboxMessageState.PROCESSING,
        retry_count=0,
        error_message=None,
        created_at=ProductCreatedEvent(
            product_id=product_id,
            organization_id=uuid4(),
        ).occurred_at,
        processed_at=None,
    )
    repository = AsyncOutboxRepository(
        messages=[
            message,
        ]
    )
    producer = FakeEventProducer()
    processor = OutboxProcessor(
        repository,
        producer,
    )

    processed_count = await processor.process_batch(
        limit=10,
    )

    assert processed_count == 1
    assert repository.processed == [
        message.id,
    ]
    assert producer.published == [
        (
            "product.created",
            "product.created",
            str(
                product_id,
            ),
            {
                "event_type": "product.created",
            },
        )
    ]


class AsyncOutboxRepository(OutboxRepository):
    def __init__(
        self,
        messages: list[OutboxMessage],
    ) -> None:
        self.messages = messages
        self.processed: list[object] = []
        self.failed: list[object] = []

    async def claim_batch(
        self,
        *,
        limit: int,
        max_retries: int,
    ) -> list[OutboxMessage]:
        del max_retries
        return self.messages[:limit]

    async def mark_processed(
        self,
        message_id: object,
    ) -> None:
        self.processed.append(
            message_id,
        )

    async def mark_failed(
        self,
        message_id: object,
        error_message: str,
    ) -> None:
        del error_message
        self.failed.append(
            message_id,
        )
