from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine
from strawberry.fastapi import GraphQLRouter

from src.api.graphql.schema import schema
from src.api.rest.health import router as health_router
from src.api.rest.metrics import router as metrics_router
from src.config.settings import Settings
from src.container import container
from src.infrastructure.auth.jwt_validator import (
    JwtValidator,
)
from src.infrastructure.auth.middleware import (
    AuthenticationMiddleware,
)
from src.infrastructure.auth.tenant_resolver import (
    TenantResolver,
)
from src.infrastructure.cache.valkey import ValkeyClient
from src.infrastructure.logging.config import (
    configure_logging,
    get_logger,
)
from src.infrastructure.observability.middleware import (
    ObservabilityMiddleware,
)
from src.infrastructure.observability.tracing import (
    configure_tracing,
    instrument_fastapi,
    instrument_sqlalchemy,
    shutdown_tracing,
    uninstrument_fastapi,
)

logger = get_logger(__name__)

graphql_router = GraphQLRouter(
    schema=schema,
)


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    settings = await container.get(Settings)
    engine = await container.get(AsyncEngine)

    configure_logging(
        settings,
    )

    configure_tracing(
        settings,
    )

    instrument_fastapi(
        app,
    )

    instrument_sqlalchemy(
        engine,
    )

    jwt_validator = JwtValidator(
        settings,
    )

    valkey = ValkeyClient(
        settings,
    )

    app.state.settings = settings
    app.state.valkey = valkey
    app.state.jwt_validator = jwt_validator
    app.state.tenant_resolver = TenantResolver()

    logger.info(
        "application_started",
    )

    yield

    logger.info(
        "application_shutdown",
    )

    uninstrument_fastapi(
        app,
    )

    shutdown_tracing()

    await jwt_validator.close()

    await valkey.close()

    await container.close()


app = FastAPI(
    title="Product Service",
    version="0.1.0",
    lifespan=lifespan,
)

setup_dishka(
    container,
    app,
)

app.add_middleware(
    ObservabilityMiddleware,
)

app.add_middleware(
    AuthenticationMiddleware,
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
