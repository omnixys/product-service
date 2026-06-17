from __future__ import annotations

from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.config.settings import Settings
from src.infrastructure.auth.keycloak import get_authenticator
from src.infrastructure.logging.config import get_logger
from src.shared.context.request_context import (
    RequestContext,
    clear_request_context,
    set_request_context,
)


logger = get_logger(__name__)


class AuthenticationMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        settings: Settings,
    ) -> None:
        super().__init__(app)

        self._settings = settings

    async def dispatch(
        self,
        request: Request,
        call_next,
    ) -> Response:
        correlation_id = (
            request.headers.get("x-correlation-id")
            or str(uuid4())
        )

        context = RequestContext(
            correlation_id=correlation_id,
        )

        try:
            authorization = request.headers.get(
                "authorization"
            )

            organization_id = request.cookies.get(
                self._settings.organization_cookie_name,
            )

            if (
                authorization
                and authorization.startswith("Bearer ")
            ):
                token = authorization.removeprefix(
                    "Bearer "
                ).strip()

                claims = (
                    get_authenticator()
                    .validate_token(token)
                )

                context.user_id = claims.sub
                context.roles = claims.get_roles()

            context.organization_id = (
                organization_id
            )

            set_request_context(context)

            response = await call_next(request)

            response.headers[
                "x-correlation-id"
            ] = correlation_id

            return response

        finally:
            clear_request_context()