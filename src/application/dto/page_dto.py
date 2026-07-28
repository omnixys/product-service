from __future__ import annotations

from dataclasses import dataclass


@dataclass(
    slots=True,
    frozen=True,
)
class Page[T]:
    items: list[T]
    total: int
    page: int
    size: int
    has_next: bool
