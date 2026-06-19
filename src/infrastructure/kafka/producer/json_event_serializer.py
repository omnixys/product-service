from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import date, datetime
from uuid import UUID


class JsonEventSerializer:
    def serialize(
        self,
        payload: Mapping[str, object],
    ) -> bytes:
        return json.dumps(
            payload,
            default=self._default,
            separators=(
                ",",
                ":",
            ),
            sort_keys=True,
        ).encode(
            "utf-8",
        )

    def _default(
        self,
        value: object,
    ) -> str:
        if isinstance(
            value,
            UUID,
        ):
            return str(
                value,
            )

        if isinstance(
            value,
            datetime | date,
        ):
            return value.isoformat()

        raise TypeError(
            f"Object of type [{value.__class__.__name__}] is not JSON serializable.",
        )
