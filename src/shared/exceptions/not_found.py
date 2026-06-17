from __future__ import annotations

from src.shared.exceptions.base import ApplicationError


class NotFoundError(ApplicationError):
    """Raised when an entity was not found."""