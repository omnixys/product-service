from __future__ import annotations

import logging
import sys
from collections.abc import Mapping, MutableMapping
from typing import Any, cast

import structlog

from src.config.settings import Settings
from src.shared.context.request_context import get_request_context


def add_request_context(
    logger: Any,
    method_name: str,
    event_dict: MutableMapping[str, Any],
) -> Mapping[str, Any]:
    del logger
    del method_name

    try:
        context = get_request_context()
    except RuntimeError:
        return event_dict

    event_dict["user_id"] = context.user_id
    event_dict["organization_id"] = context.organization_id
    event_dict["correlation_id"] = context.correlation_id
    event_dict["trace_id"] = context.trace_id
    event_dict["span_id"] = context.span_id

    return event_dict


def configure_logging(
    settings: Settings,
) -> None:
    timestamper = structlog.processors.TimeStamper(
        fmt="iso",
        utc=True,
    )

    processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        add_request_context,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        timestamper,
        structlog.processors.JSONRenderer(),
    ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        level=settings.log_level.upper(),
        stream=sys.stdout,
        format="%(message)s",
        force=True,
    )


def get_logger(
    name: str,
) -> structlog.stdlib.BoundLogger:
    return cast(
        structlog.stdlib.BoundLogger,
        structlog.get_logger(name),
    )
