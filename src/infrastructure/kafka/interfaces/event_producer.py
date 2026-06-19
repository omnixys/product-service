from __future__ import annotations

from typing import Protocol

from src.domain.events.domain_event import DomainEvent


class EventProducer(Protocol):
    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def publish(
        self,
        event: DomainEvent,
    ) -> None: ...
