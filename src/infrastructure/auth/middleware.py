from __future__ import annotations

from typing import Any, cast
from uuid import uuid4

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from src.infrastructure.auth.jwt_validator import JwtValidator
from src.infrastructure.auth.tenant_resolver import TenantResolver
from src.infrastructure.observability.metrics import (
    AUTHENTICATION_FAILURES_TOTAL,
)
from src.shared.context.request_context import (
    RequestContext,
    clear_request_context,
    set_request_context,
)
from src.shared.exceptions import AuthenticationError, AuthorizationError


class AuthenticationMiddleware:
    def __init__(
        self,
        app: ASGIApp,
    ) -> None:
        self._app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http":
            await self._app(
                scope,
                receive,
                send,
            )
            return

        headers = {
            key.decode().lower(): value.decode()
            for key, value in scope["headers"]
        }
        correlation_id = headers.get(
            "x-correlation-id",
            str(
                uuid4(),
            ),
        )
        context = RequestContext(
            correlation_id=correlation_id,
        )

        try:
            token = self._bearer_token(
                headers.get(
                    "authorization",
                )
            )

            if token is not None:
                app = cast(
                    Any,
                    scope.get(
                        "app",
                    ),
                )
                validator = cast(
                    JwtValidator,
                    app.state.jwt_validator,
                )
                tenant_resolver = cast(
                    TenantResolver,
                    app.state.tenant_resolver,
                )
                claims = await validator.validate_token(
                    token,
                )

                context.user_id = claims.sub
                context.organization_id = tenant_resolver.resolve_organization_id(
                    claims,
                )
                context.roles = claims.get_roles()
                context.scope = claims.get_scope()

            set_request_context(
                context,
            )

            async def send_wrapper(
                message: Message,
            ) -> None:
                if message["type"] == "http.response.start":
                    headers_list = list(
                        message["headers"],
                    )
                    headers_list.append(
                        (
                            b"x-correlation-id",
                            correlation_id.encode(),
                        )
                    )
                    message["headers"] = headers_list

                await send(
                    message,
                )

            await self._app(
                scope,
                receive,
                send_wrapper,
            )
        except (AuthenticationError, AuthorizationError) as exc:
            AUTHENTICATION_FAILURES_TOTAL.inc()
            response = JSONResponse(
                {
                    "detail": str(
                        exc,
                    )
                },
                status_code=401,
                headers={
                    "x-correlation-id": correlation_id,
                },
            )
            await response(
                scope,
                receive,
                send,
            )
        finally:
            clear_request_context()

    def _bearer_token(
        self,
        authorization: str | None,
    ) -> str | None:
        if authorization is None:
            return None

        if not authorization.startswith(
            "Bearer ",
        ):
            raise AuthenticationError(
                "Unsupported authorization header.",
            )

        token = authorization.removeprefix(
            "Bearer ",
        ).strip()

        if not token:
            raise AuthenticationError(
                "Bearer token is empty.",
            )

        return token
