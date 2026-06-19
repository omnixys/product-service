from __future__ import annotations

from datetime import datetime
from uuid import UUID

import strawberry


@strawberry.type
class ProductAttributePayload:
    id: UUID

    product_id: UUID

    organization_id: UUID

    name: str

    value: str

    created_at: datetime

    updated_at: datetime
