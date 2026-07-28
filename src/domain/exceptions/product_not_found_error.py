from __future__ import annotations

from src.domain.exceptions.domain_error import (
    DomainError,
)


class ProductNotFoundError(
    DomainError,
):
    def __init__(
        self,
        identifier: object,
    ) -> None:
        super().__init__(
            f"Product [{identifier}] was not found.",
        )
