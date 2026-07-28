from __future__ import annotations

from dataclasses import dataclass


@dataclass(
    frozen=True,
    slots=True,
    kw_only=True,
)
class Weight:
    kilograms: float

    def __post_init__(self) -> None:
        if self.kilograms <= 0:
            raise ValueError(
                "Weight must be positive.",
            )
