from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.events.domain_event import DomainEvent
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


class OutboxRepository:
    def __init__(
        self,
        session: AsyncSession,
        mapper: OutboxMessageMapper,
    ) -> None:
        self._session = session
        self._mapper = mapper

    async def add_events(
        self,
        *,
        events: Sequence[DomainEvent],
        aggregate_type: str,
        aggregate_id: UUID,
    ) -> None:
        for event in events:
            self._session.add(
                self._mapper.to_model(
                    event=event,
                    aggregate_type=aggregate_type,
                    aggregate_id=aggregate_id,
                )
            )

        await self._session.flush()

    async def claim_batch(
        self,
        *,
        limit: int,
        max_retries: int,
    ) -> list[OutboxMessage]:
        statement = (
            select(
                OutboxMessageModel,
            )
            .where(
                OutboxMessageModel.state.in_(
                    [
                        OutboxMessageState.PENDING.value,
                        OutboxMessageState.FAILED.value,
                    ]
                ),
                OutboxMessageModel.retry_count < max_retries,
            )
            .order_by(
                OutboxMessageModel.created_at.asc(),
            )
            .limit(
                limit,
            )
            .with_for_update(
                skip_locked=True,
            )
        )

        result = await self._session.execute(
            statement,
        )
        models = list(
            result.scalars().all(),
        )

        for model in models:
            model.state = OutboxMessageState.PROCESSING.value
            model.error_message = None

        await self._session.flush()

        return [
            self._mapper.to_message(
                model,
            )
            for model in models
        ]

    async def mark_processed(
        self,
        message_id: UUID,
    ) -> None:
        model = await self._get_model(
            message_id,
        )
        model.state = OutboxMessageState.PROCESSED.value
        model.processed_at = datetime.now(
            UTC,
        )
        model.error_message = None

        await self._session.flush()

    async def mark_failed(
        self,
        message_id: UUID,
        error_message: str,
    ) -> None:
        model = await self._get_model(
            message_id,
        )
        model.state = OutboxMessageState.FAILED.value
        model.retry_count += 1
        model.error_message = error_message[:4000]
        model.processed_at = None

        await self._session.flush()

    async def _get_model(
        self,
        message_id: UUID,
    ) -> OutboxMessageModel:
        model = await self._session.get(
            OutboxMessageModel,
            message_id,
        )

        if model is None:
            raise LookupError(
                f"Outbox message [{message_id}] was not found.",
            )

        return model
