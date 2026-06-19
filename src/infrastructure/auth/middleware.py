from __future__ import annotations

import json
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
        protected = self._is_protected(
            scope,
        )
        body: bytes | None = None

        if protected:
            body = await self._read_body(
                receive,
            )
            receive = self._receive_from_body(
                body,
            )

        try:
            token = self._bearer_token(
                headers.get(
                    "authorization",
                )
            )

            if protected and token is None:
                raise AuthenticationError(
                    "Authentication required.",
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

            required_scope = self._required_scope(
                scope=scope,
                body=body,
            )
            if required_scope is not None and required_scope not in context.scope:
                raise AuthorizationError(
                    f"Required scope '{required_scope}' is missing.",
                )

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
        except AuthenticationError as exc:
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
        except AuthorizationError as exc:
            response = JSONResponse(
                {
                    "detail": str(
                        exc,
                    )
                },
                status_code=403,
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

    def _is_protected(
        self,
        scope: Scope,
    ) -> bool:
        return scope.get(
            "path",
        ) == "/graphql"

    async def _read_body(
        self,
        receive: Receive,
    ) -> bytes:
        chunks: list[bytes] = []

        while True:
            message = await receive()
            if message["type"] != "http.request":
                break

            body = message.get(
                "body",
                b"",
            )
            if isinstance(
                body,
                bytes,
            ):
                chunks.append(
                    body,
                )

            if not message.get(
                "more_body",
                False,
            ):
                break

        return b"".join(
            chunks,
        )

    def _receive_from_body(
        self,
        body: bytes,
    ) -> Receive:
        sent = False

        async def receive() -> Message:
            nonlocal sent

            if sent:
                return {
                    "type": "http.request",
                    "body": b"",
                    "more_body": False,
                }

            sent = True
            return {
                "type": "http.request",
                "body": body,
                "more_body": False,
            }

        return receive

    def _required_scope(
        self,
        *,
        scope: Scope,
        body: bytes | None,
    ) -> str | None:
        if not self._is_protected(
            scope,
        ):
            return None

        if body is None:
            return "product:read"

        try:
            payload = json.loads(
                body,
            )
        except json.JSONDecodeError:
            return "product:read"

        if not isinstance(
            payload,
            dict,
        ):
            return "product:read"

        query = payload.get(
            "query",
        )
        if isinstance(
            query,
            str,
        ) and query.lstrip().startswith(
            "mutation",
        ):
            return "product:write"

        return "product:read"
