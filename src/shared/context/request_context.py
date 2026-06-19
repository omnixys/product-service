from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field
from uuid import UUID


@dataclass(slots=True)
class RequestContext:
    user_id: str | None = None
    organization_id: UUID | None = None

    roles: set[str] = field(default_factory=set)
    scope: set[str] = field(default_factory=set)

    correlation_id: str | None = None
    trace_id: str | None = None
    span_id: str | None = None


_request_context: ContextVar[RequestContext | None] = ContextVar(
    "request_context",
    default=None,
)


def get_request_context() -> RequestContext:
    ctx = _request_context.get()

    if ctx is None:
        raise RuntimeError(
            "Request context not initialized.",
        )

    return ctx

def set_request_context(context: RequestContext) -> None:
    _request_context.set(context)


def clear_request_context() -> None:
    _request_context.set(RequestContext())
