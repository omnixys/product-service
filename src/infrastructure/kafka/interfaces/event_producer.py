from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol

from src.domain.events.domain_event import DomainEvent


class EventProducer(Protocol):
    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def publish(
        self,
        event: DomainEvent,
    ) -> None: ...

    async def publish_raw(
        self,
        *,
        topic: str,
        event_type: str,
        key: str,
        payload: Mapping[str, object],
    ) -> None: ...
