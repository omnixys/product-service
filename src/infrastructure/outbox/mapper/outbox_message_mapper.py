from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from uuid import UUID

from src.domain.events.domain_event import DomainEvent
from src.infrastructure.outbox.models.outbox_message import OutboxMessage
from src.infrastructure.outbox.models.outbox_message_model import (
    OutboxMessageModel,
)
from src.infrastructure.outbox.models.outbox_message_state import (
    OutboxMessageState,
)

type JsonValue = (
    str
    | int
    | float
    | bool
    | None
    | list["JsonValue"]
    | dict[str, "JsonValue"]
)


class OutboxMessageMapper:
    def to_model(
        self,
        *,
        event: DomainEvent,
        aggregate_type: str,
        aggregate_id: UUID,
    ) -> OutboxMessageModel:
        return OutboxMessageModel(
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            event_type=event.event_type,
            payload=self._event_payload(
                event,
            ),
            state=OutboxMessageState.PENDING.value,
        )

    def to_message(
        self,
        model: OutboxMessageModel,
    ) -> OutboxMessage:
        return OutboxMessage(
            id=model.id,
            aggregate_type=model.aggregate_type,
            aggregate_id=model.aggregate_id,
            event_type=model.event_type,
            payload=model.payload,
            state=OutboxMessageState(
                model.state,
            ),
            retry_count=model.retry_count,
            error_message=model.error_message,
            created_at=model.created_at,
            processed_at=model.processed_at,
        )

    def _event_payload(
        self,
        event: DomainEvent,
    ) -> dict[str, object]:
        if not is_dataclass(event):
            raise TypeError(
                f"Event [{event.__class__.__name__}] must be a dataclass.",
            )

        data: dict[str, JsonValue] = {}
        for field in fields(event):
            if field.name in {
                "event_id",
                "occurred_at",
            }:
                continue

            data[field.name] = self._to_json_value(
                getattr(
                    event,
                    field.name,
                )
            )

        return {
            "event_id": str(
                event.event_id,
            ),
            "event_type": event.event_type,
            "occurred_at": event.occurred_at.isoformat(),
            "data": data,
        }

    def _to_json_value(
        self,
        value: object,
    ) -> JsonValue:
        if value is None or isinstance(
            value,
            str | int | float | bool,
        ):
            return value

        if isinstance(
            value,
            UUID,
        ):
            return str(
                value,
            )

        if isinstance(
            value,
            datetime | date,
        ):
            return value.isoformat()

        if isinstance(
            value,
            Mapping,
        ):
            return {
                str(
                    key,
                ): self._to_json_value(
                    nested_value,
                )
                for key, nested_value in value.items()
            }

        if isinstance(
            value,
            Sequence,
        ) and not isinstance(
            value,
            str | bytes | bytearray,
        ):
            return [
                self._to_json_value(
                    nested_value,
                )
                for nested_value in value
            ]

        raise TypeError(
            f"Object of type [{value.__class__.__name__}] is not JSON serializable.",
        )
