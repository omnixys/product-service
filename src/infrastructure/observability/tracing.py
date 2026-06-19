from __future__ import annotations

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.aiokafka import AIOKafkaInstrumentor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import (
    HTTPXClientInstrumentor,
)
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.sqlalchemy import (
    SQLAlchemyInstrumentor,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
)
from sqlalchemy.ext.asyncio import AsyncEngine

from src.config.settings import Settings

_tracing_configured = False
_httpx_instrumented = False
_logging_instrumented = False
_sqlalchemy_instrumented = False
_aiokafka_instrumented = False


def configure_tracing(
    settings: Settings,
) -> None:
    global _httpx_instrumented
    global _logging_instrumented
    global _tracing_configured

    if _tracing_configured:
        return

    resource = Resource.create(
        {
            "service.name": settings.service_name,
            "deployment.environment": settings.environment.value,
        },
    )

    provider = TracerProvider(
        resource=resource,
    )

    exporter = OTLPSpanExporter(
        endpoint=settings.otel_exporter_otlp_endpoint,
        insecure=True,
    )

    processor = BatchSpanProcessor(
        exporter,
    )

    provider.add_span_processor(
        processor,
    )

    trace.set_tracer_provider(
        provider,
    )

    HTTPXClientInstrumentor().instrument()
    _httpx_instrumented = True

    LoggingInstrumentor().instrument(
        set_logging_format=False,
    )
    _logging_instrumented = True
    _tracing_configured = True


def instrument_fastapi(
    app: FastAPI,
) -> None:
    FastAPIInstrumentor.instrument_app(
        app,
    )


def instrument_sqlalchemy(
    engine: AsyncEngine,
) -> None:
    global _sqlalchemy_instrumented

    if _sqlalchemy_instrumented:
        return

    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine,
    )
    _sqlalchemy_instrumented = True


def instrument_aiokafka() -> None:
    global _aiokafka_instrumented

    if _aiokafka_instrumented:
        return

    AIOKafkaInstrumentor().instrument()
    _aiokafka_instrumented = True


def uninstrument_fastapi(
    app: FastAPI,
) -> None:
    FastAPIInstrumentor.uninstrument_app(
        app,
    )


def shutdown_tracing() -> None:
    global _aiokafka_instrumented
    global _httpx_instrumented
    global _logging_instrumented
    global _sqlalchemy_instrumented
    global _tracing_configured

    if _aiokafka_instrumented:
        AIOKafkaInstrumentor().uninstrument()
        _aiokafka_instrumented = False

    if _sqlalchemy_instrumented:
        SQLAlchemyInstrumentor().uninstrument()
        _sqlalchemy_instrumented = False

    if _httpx_instrumented:
        HTTPXClientInstrumentor().uninstrument()
        _httpx_instrumented = False

    if _logging_instrumented:
        LoggingInstrumentor().uninstrument()
        _logging_instrumented = False

    provider = trace.get_tracer_provider()
    if isinstance(
        provider,
        TracerProvider,
    ):
        provider.shutdown()

    _tracing_configured = False
