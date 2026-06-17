from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field


@dataclass(slots=True)
class RequestContext:
    user_id: str | None = None
    organization_id: str | None = None

    roles: set[str] = field(default_factory=set)

    correlation_id: str | None = None
    trace_id: str | None = None
    span_id: str | None = None


_request_context: ContextVar[RequestContext] = ContextVar(
    "request_context",
    default=RequestContext(),
)


def get_request_context() -> RequestContext:
    return _request_context.get()


def set_request_context(context: RequestContext) -> None:
    _request_context.set(context)


def clear_request_context() -> None:
    _request_context.set(RequestContext())