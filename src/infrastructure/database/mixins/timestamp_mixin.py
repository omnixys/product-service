from __future__ import annotations

from datetime import datetime

from database import UtcDateTime
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False, server_default=func.now(), onupdate=func.now())
