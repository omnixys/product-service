from __future__ import annotations

from dataclasses import dataclass


@dataclass(
    frozen=True,
    slots=True,
    kw_only=True,
)
class ProductDimensions:
    width: float
    height: float
    length: float

    def __post_init__(self) -> None:
        if (
            self.width <= 0
            or self.height <= 0
            or self.length <= 0
        ):
            raise ValueError(
                "Dimensions must be positive.",
            )
