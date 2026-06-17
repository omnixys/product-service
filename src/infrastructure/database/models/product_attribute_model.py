from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import (
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base
from src.infrastructure.database.mixins.id_mixin import IdMixin
from src.infrastructure.database.mixins.organization_mixin import (
    OrganizationMixin,
)
from src.infrastructure.database.mixins.timestamp_mixin import (
    TimestampMixin,
)

if TYPE_CHECKING:
    from src.infrastructure.database.models.product_model import (
        ProductModel,
    )


class ProductAttributeModel(
    Base,
    IdMixin,
    OrganizationMixin,
    TimestampMixin,
):
    __tablename__ = "product_attributes"

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "name",
            name="uq_product_attributes_product_id_name",
        ),
        Index(
            "ix_product_attributes_product_id",
            "product_id",
        ),
    )


    product_id: Mapped[UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey(
            "products.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )




    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    value: Mapped[str] = mapped_column(
        String(2000),
        nullable=False,
    )

    product: Mapped[ProductModel] = relationship(
        back_populates="attributes",
    )