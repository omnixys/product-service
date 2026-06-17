from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import ClassVar
from uuid import UUID


@dataclass(
    slots=True,
    kw_only=True,
)
class DomainEvent:
    event_id: UUID = field(
        default_factory=uuid.uuid7,
    )

    occurred_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC,
        ),
    )

    event_type: ClassVar[str] = ""