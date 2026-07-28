from __future__ import annotations

from dataclasses import dataclass


@dataclass(
    frozen=True,
    slots=True,
    kw_only=True,
)
class Slug:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError(
                "Slug must not be empty.",
            )
