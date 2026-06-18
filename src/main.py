from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import (
    FastAPIInstrumentor,
)
from strawberry.fastapi import GraphQLRouter

from src.api.graphql.schema import schema
from src.api.rest.health import router as health_router
from src.api.rest.metrics import router as metrics_router
from src.config.settings import get_settings
from src.infrastructure.auth.auth_middleware import (
    AuthenticationMiddleware,
)
from src.infrastructure.auth.keycloak import (
    initialize_keycloak,
)
from src.infrastructure.cache.valkey import ValkeyClient
from src.infrastructure.database.session import (
    initialize_database,
    shutdown_database,
)
from src.infrastructure.logging.config import (
    configure_logging,
    get_logger,
)
from src.infrastructure.observability.middleware import (
    ObservabilityMiddleware,
)
from src.infrastructure.observability.tracing import (
    configure_tracing,
)

logger = get_logger(__name__)

graphql_router = GraphQLRouter(
    schema=schema,
)


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    settings = get_settings()

    configure_logging(
        settings,
    )

    configure_tracing(
        settings,
    )

    initialize_database(
        settings,
    )

    initialize_keycloak(
        settings,
    )

    valkey = ValkeyClient(
        settings,
    )

    app.state.settings = settings
    app.state.valkey = valkey

    FastAPIInstrumentor.instrument_app(
        app,
    )

    logger.info(
        "application_started",
    )

    yield

    logger.info(
        "application_shutdown",
    )

    FastAPIInstrumentor.uninstrument_app(
        app,
    )

    await valkey.close()

    await shutdown_database()


app = FastAPI(
    title="Product Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    ObservabilityMiddleware,
)

app.add_middleware(
    AuthenticationMiddleware,
    settings=get_settings(),
)

app.include_router(
    health_router,
)

app.include_router(
    metrics_router,
)

app.include_router(
    graphql_router,
    prefix="/graphql",
)

