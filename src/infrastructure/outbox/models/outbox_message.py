from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.infrastructure.outbox.models.outbox_message_state import (
    OutboxMessageState,
)


@dataclass(slots=True, frozen=True)
class OutboxMessage:
    id: UUID
    aggregate_type: str
    aggregate_id: UUID
    event_type: str
    payload: dict[str, object]
    state: OutboxMessageState
    retry_count: int
    error_message: str | None
    created_at: datetime
    processed_at: datetime | None
