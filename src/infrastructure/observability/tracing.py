from __future__ import annotations

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.httpx import (
    HTTPXClientInstrumentor,
)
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


def configure_tracing(
    settings: Settings,
) -> None:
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


def instrument_sqlalchemy(
    engine: AsyncEngine,
) -> None:
    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine,
    )