from __future__ import annotations

from src.domain.exceptions.domain_error import (
    DomainError,
)


class DuplicateSkuError(
    DomainError,
):
    def __init__(
        self,
        sku: str,
    ) -> None:
        super().__init__(
            f"Product sku [{sku}] already exists.",
        )
