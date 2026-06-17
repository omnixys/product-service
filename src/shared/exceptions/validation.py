from __future__ import annotations

from src.shared.exceptions.base import ApplicationError


class ValidationError(ApplicationError):
    """Raised when validation fails."""