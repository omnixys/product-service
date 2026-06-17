from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar
from uuid import UUID

from src.domain.events.domain_event import DomainEvent


@dataclass(
    slots=True,
    kw_only=True,
)
class ProductDeletedEvent(
    DomainEvent,
):
    product_id: UUID
    organization_id: UUID

    event_type: ClassVar[str]  = "product.deleted"