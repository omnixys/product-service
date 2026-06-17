from __future__ import annotations

from uuid import UUID

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.types import generate_uuid7


class IdMixin:
    id: Mapped[UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        primary_key=True,
        default=generate_uuid7,
    )