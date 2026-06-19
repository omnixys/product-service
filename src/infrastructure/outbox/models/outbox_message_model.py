from __future__ import annotations

from datetime import datetime
from uuid import UUID

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import Index, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base
from src.infrastructure.database.mixins.id_mixin import IdMixin
from src.infrastructure.database.types import JsonB, UtcDateTime
from src.infrastructure.outbox.models.outbox_message_state import (
    OutboxMessageState,
)


class OutboxMessageModel(
    Base,
    IdMixin,
):
    __tablename__ = "outbox_messages"
    __table_args__ = (
        Index(
            "ix_outbox_messages_state_created_at",
            "state",
            "created_at",
        ),
        Index(
            "ix_outbox_messages_aggregate",
            "aggregate_type",
            "aggregate_id",
        ),
        Index(
            "ix_outbox_messages_event_type",
            "event_type",
        ),
    )

    aggregate_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    aggregate_id: Mapped[UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        nullable=False,
    )

    event_type: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    payload: Mapped[dict[str, object]] = mapped_column(
        JsonB,
        nullable=False,
    )

    state: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=OutboxMessageState.PENDING.value,
        server_default=text(
            f"'{OutboxMessageState.PENDING.value}'",
        ),
    )

    retry_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text(
            "0",
        ),
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
    )

    created_at: Mapped[datetime] = mapped_column(
        UtcDateTime,
        nullable=False,
        server_default=func.now(),
    )

    processed_at: Mapped[datetime | None] = mapped_column(
        UtcDateTime,
    )
