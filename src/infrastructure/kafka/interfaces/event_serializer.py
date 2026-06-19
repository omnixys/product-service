from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol


class EventSerializer(Protocol):
    def serialize(
        self,
        payload: Mapping[str, object],
    ) -> bytes: ...
