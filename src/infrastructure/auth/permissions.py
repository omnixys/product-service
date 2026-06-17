from __future__ import annotations

from uuid import UUID

from src.shared.context.request_context import get_request_context
from src.shared.exceptions.auth import (
    AuthenticationError,
    AuthorizationError,
)


def require_authenticated_user() -> None:
    context = get_request_context()

    if context.user_id is None:
        raise AuthenticationError(
            "Authentication required."
        )


def require_role(role: str) -> None:
    require_authenticated_user()

    context = get_request_context()

    if role not in context.roles:
        raise AuthorizationError(
            f"Required role '{role}' is missing."
        )


def require_any_role(
    roles: set[str] | list[str],
) -> None:
    require_authenticated_user()

    context = get_request_context()

    required_roles = set(roles)

    if context.roles.isdisjoint(
        required_roles,
    ):
        raise AuthorizationError(
            "Required role is missing."
        )


def require_organization() -> UUID:
    context = get_request_context()

    if context.organization_id is None:
        raise AuthorizationError(
            "Organization context is missing."
        )

    return context.organization_id


def require_organization_access(
    organization_id: UUID,
) -> None:
    context = get_request_context()

    if context.organization_id != organization_id:
        raise AuthorizationError(
            "Organization access denied."
        )