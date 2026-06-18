from __future__ import annotations

from dataclasses import dataclass

from src.application.services.product_read_service import (
    ProductReadService,
)
from src.application.services.product_write_service import (
    ProductWriteService,
)


@dataclass(
    slots=True,
    kw_only=True,
)
class GraphQlContext:
    organization_id: str

    product_read_service: ProductReadService

    product_write_service: ProductWriteService