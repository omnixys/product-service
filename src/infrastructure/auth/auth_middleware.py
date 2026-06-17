from __future__ import annotations

from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from src.config.settings import Settings
from src.infrastructure.auth.keycloak import get_authenticator
from src.infrastructure.logging.config import get_logger
from src.shared.context.request_context import (
    RequestContext,
    clear_request_context,
    set_request_context,
)

logger = get_logger(__name__)


class AuthenticationMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        settings: Settings,
    ) -> None:
        self._app = app
        self._settings = settings

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        headers = {
            key.decode().lower(): value.decode()
            for key, value in scope["headers"]
        }

        correlation_id = headers.get(
            "x-correlation-id",
            str(uuid4()),
        )

        context = RequestContext(
            correlation_id=correlation_id,
        )

        try:
            authorization = headers.get(
                "authorization",
            )

            if (
                authorization
                and authorization.startswith(
                    "Bearer "
                )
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

            set_request_context(
                context,
            )

            async def send_wrapper(
                message: Message,
            ) -> None:
                if (
                    message["type"]
                    == "http.response.start"
                ):
                    headers_list = list(
                        message["headers"]
                    )

                    headers_list.append(
                        (
                            b"x-correlation-id",
                            correlation_id.encode(),
                        )
                    )

                    message["headers"] = headers_list

                await send(message)

            await self._app(
                scope,
                receive,
                send_wrapper,
            )

        finally:
            clear_request_context()