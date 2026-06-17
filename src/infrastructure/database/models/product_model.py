from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    Float,
    Index,
    String,
    Text,
    UniqueConstraint,
    text,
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
from src.infrastructure.database.mixins.version_mixin import VersionMixin
from src.infrastructure.database.types import JsonB

if TYPE_CHECKING:
    from src.infrastructure.database.models.product_attribute_model import (
        ProductAttributeModel,
    )


class ProductModel(
    Base,
    IdMixin,
    OrganizationMixin,
    TimestampMixin,
    VersionMixin,
):
    __tablename__ = "products"

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "sku",
            name="uq_products_organization_id_sku",
        ),
        UniqueConstraint(
            "organization_id",
            "slug",
            name="uq_products_organization_id_slug",
        ),
        Index(
            "ix_products_brand",
            "brand",
        ),
        Index(
            "ix_products_category",
            "category",
        ),
    )

    sku: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
    )

    brand: Mapped[str | None] = mapped_column(
        String(255),
    )

    category: Mapped[str | None] = mapped_column(
        String(255),
    )

    image_url: Mapped[str | None] = mapped_column(
        Text,
    )

    gallery_urls: Mapped[list[str]] = mapped_column(
        JsonB,
        nullable=False,
        server_default=text("'[]'::jsonb"),
    )

    active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    weight: Mapped[float | None] = mapped_column(
        Float,
    )

    width: Mapped[float | None] = mapped_column(
        Float,
    )

    height: Mapped[float | None] = mapped_column(
        Float,
    )

    length: Mapped[float | None] = mapped_column(
        Float,
    )

    attributes: Mapped[list[ProductAttributeModel]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )