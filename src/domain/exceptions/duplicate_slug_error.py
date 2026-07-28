from __future__ import annotations

from src.domain.exceptions.domain_error import (
    DomainError,
)


class DuplicateSlugError(
    DomainError,
):
    def __init__(
        self,
        slug: str,
    ) -> None:
        super().__init__(
            f"Product slug [{slug}] already exists.",
        )
