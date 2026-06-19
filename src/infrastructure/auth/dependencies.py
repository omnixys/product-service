from __future__ import annotations

from uuid import UUID

from src.shared.context.request_context import RequestContext, get_request_context
from src.shared.exceptions import AuthenticationError, AuthorizationError


def current_context() -> RequestContext:
    return get_request_context()


def current_user_id() -> str:
    context = get_request_context()

    if context.user_id is None:
        raise AuthenticationError(
            "Authentication required.",
        )

    return context.user_id


def current_organization_id() -> UUID:
    context = get_request_context()

    if context.organization_id is None:
        raise AuthorizationError(
            "Organization context is missing.",
        )

    return context.organization_id


def require_scope(
    required_scope: str,
) -> None:
    context = get_request_context()

    if required_scope not in context.scope:
        raise AuthorizationError(
            f"Required scope '{required_scope}' is missing.",
        )
