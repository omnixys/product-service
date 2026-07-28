from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(
    slots=True,
    kw_only=True,
)
class ProductAttribute:
    id: UUID
    product_id: UUID
    organization_id: UUID

    name: str
    value: str

    created_at: datetime
    updated_at: datetime
