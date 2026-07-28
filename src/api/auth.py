from uuid import UUID

from omnixys_security.request_context import current_request_context


class AuthorizationError(Exception):
    ...


def require_organization() -> UUID:
    ctx = current_request_context()
    if ctx is None or ctx.organization_id is None:
        raise AuthorizationError("Organization context is required.")
    return UUID(ctx.organization_id)
