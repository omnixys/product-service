from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.domain.events.domain_event import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductCreatedEvent(DomainEvent):
    event_type: str = "product.created"
    product_id: UUID
