from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from omnixys_cache import CacheClient
from omnixys_graphql import create_graphql_router
from omnixys_observability import (
    configure_logging,
    configure_tracing,
    instrument_fastapi,
    shutdown_tracing,
    uninstrument_fastapi,
)
from omnixys_observability.metrics import ObservabilityMiddleware
from omnixys_security import JwtValidator, RateLimiter, RateLimitMiddleware, SecurityMiddleware

from src.api.graphql.schema import schema
from src.api.rest.health import router as health_router
from src.api.rest.metrics import router as metrics_router
from src.config import get_settings
from src.container import container
from src.middleware import ContextBridgeMiddleware

logger = __import__("structlog").get_logger(__name__)

settings = get_settings()

jwt_validator = JwtValidator(
    jwks_url=settings.keycloak.jwks_url,
    issuer=settings.keycloak.issuer,
    audience=settings.keycloak.audience,
)

cache = CacheClient(
    url=settings.cache.url,
    key_prefix=settings.cache.key_prefix,
    password=settings.cache.password,
)

rate_limiter = RateLimiter(
    redis_client=cache,
    default_limit=settings.security.rate_limit.default_limit,
    default_window_ms=settings.security.rate_limit.default_window_ms,
)

graphql_router = create_graphql_router(schema=schema)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging(settings.core.log_level)
    configure_tracing(
        service_name=settings.core.service_name,
        otlp_endpoint=settings.observability.otlp_endpoint,
        environment=settings.core.environment,
        enabled=settings.observability.tracing_enabled,
        sampling_probability=settings.observability.sampling_probability,
    )
    instrument_fastapi(app)

    logger.info("application_started")

    try:
        yield
    finally:
        logger.info("application_shutdown")
        uninstrument_fastapi(app)
        shutdown_tracing()
        await cache.close()
        await container.close()


app = FastAPI(title="Product Service", version="0.2.0", lifespan=lifespan)

setup_dishka(container, app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allowed_methods,
    allow_headers=settings.cors_allowed_headers,
)
app.add_middleware(ObservabilityMiddleware)
app.add_middleware(SecurityMiddleware, jwt_validator=jwt_validator)
app.add_middleware(ContextBridgeMiddleware)
app.add_middleware(RateLimitMiddleware, limiter=rate_limiter)

app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(graphql_router, prefix="/graphql")
