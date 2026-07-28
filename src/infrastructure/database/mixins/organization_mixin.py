from uuid import UUID

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column


class OrganizationMixin:
    organization_id: Mapped[UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
