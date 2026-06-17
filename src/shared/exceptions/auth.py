from __future__ import annotations

from src.shared.exceptions.base import ApplicationError


class AuthenticationError(ApplicationError):
    """Raised when authentication fails."""


class AuthorizationError(ApplicationError):
    """Raised when authorization fails."""


class TokenValidationError(AuthenticationError):
    """Raised when a JWT token is invalid."""