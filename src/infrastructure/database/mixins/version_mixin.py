from __future__ import annotations

from sqlalchemy.orm import Mapped, mapped_column


class VersionMixin:
    version: Mapped[int] = mapped_column(
        nullable=False,
        default=1,
    )

    __mapper_args__ = {
        "version_id_col": version,
    }
