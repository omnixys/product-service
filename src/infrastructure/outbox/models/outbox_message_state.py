from __future__ import annotations

from enum import StrEnum


class OutboxMessageState(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
