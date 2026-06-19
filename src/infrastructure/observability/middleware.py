from __future__ import annotations

import time

from opentelemetry import trace
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from src.infrastructure.observability.metrics import (
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_TOTAL,
)
from src.shared.context.request_context import get_request_context


class ObservabilityMiddleware:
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
            await self._app(scope, receive, send)
            return

        method = scope["method"]
        path = scope["path"]

        start_time = time.perf_counter()

        status_code = 500

        async def send_wrapper(
            message: Message,
        ) -> None:
            nonlocal status_code

            if message["type"] == "http.response.start":
                status_code = message["status"]

            await send(message)

        try:
            span = trace.get_current_span()
            span_context = span.get_span_context()

            if span_context.is_valid:
                try:
                    request_context = get_request_context()
                except RuntimeError:
                    request_context = None

                if request_context is not None:
                    request_context.trace_id = format(
                        span_context.trace_id,
                        "032x",
                    )
                    request_context.span_id = format(
                        span_context.span_id,
                        "016x",
                    )

            await self._app(
                scope,
                receive,
                send_wrapper,
            )

        finally:
            duration = time.perf_counter() - start_time

            HTTP_REQUESTS_TOTAL.labels(
                method=method,
                path=path,
                status_code=str(status_code),
            ).inc()

            HTTP_REQUEST_DURATION_SECONDS.labels(
                method=method,
                path=path,
            ).observe(duration)
