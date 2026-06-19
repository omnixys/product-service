from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from datetime import datetime
from uuid import UUID

from src.domain.events.domain_event import DomainEvent
from src.infrastructure.kafka.producer.topics import topic_for_event_type


@dataclass(slots=True, frozen=True)
class KafkaEventMessage:
    topic: str
    key: str
    event_id: UUID
    event_type: str
    occurred_at: datetime
    payload: dict[str, object]

    def to_dict(self) -> dict[str, object]:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "occurred_at": self.occurred_at,
            "payload": self.payload,
        }


class DomainEventKafkaMapper:
    def to_message(
        self,
        event: DomainEvent,
    ) -> KafkaEventMessage:
        if not is_dataclass(event):
            raise TypeError(
                f"Event [{event.__class__.__name__}] must be a dataclass.",
            )

        payload = self._payload_from_event(
            event,
        )
        aggregate_id = self._aggregate_id_from_payload(
            event,
            payload,
        )

        return KafkaEventMessage(
            topic=topic_for_event_type(event.event_type),
            key=str(aggregate_id),
            event_id=event.event_id,
            event_type=event.event_type,
            occurred_at=event.occurred_at,
            payload=payload,
        )

    def _payload_from_event(
        self,
        event: DomainEvent,
    ) -> dict[str, object]:
        payload: dict[str, object] = {}

        for field in fields(event):
            if field.name in {
                "event_id",
                "occurred_at",
            }:
                continue

            payload[field.name] = getattr(
                event,
                field.name,
            )

        return payload

    def _aggregate_id_from_payload(
        self,
        event: DomainEvent,
        payload: dict[str, object],
    ) -> UUID:
        candidate = payload.get(
            "product_id",
        )

        if isinstance(
            candidate,
            UUID,
        ):
            return candidate

        return event.event_id
