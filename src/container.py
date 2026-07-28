from __future__ import annotations

from collections.abc import AsyncGenerator

from dishka import Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import FastapiProvider
from database import DatabaseSessionManager
from omnixys_kafka import JsonEventSerializer
from omnixys_outbox import OutboxProcessor, OutboxPublisher, OutboxRepository
from omnixys_security import JwtValidator, RateLimiter
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from src.application.services import ProductReadService, ProductWriteService
from src.config import ProductSettings, get_settings
from src.domain.repositories.product_repository import ProductRepository
from src.infrastructure.database.repositories import SqlAlchemyProductRepository


class ConfigProvider(Provider):
    scope = Scope.APP

    @provide
    def settings(self) -> ProductSettings:
        return get_settings()


class DatabaseProvider(Provider):
    scope = Scope.APP

    @provide
    def manager(self, settings: ProductSettings) -> DatabaseSessionManager:
        return DatabaseSessionManager(
            url=settings.database.url,
            echo=settings.database.echo,
            pool_size=settings.database.pool_size,
            max_overflow=settings.database.max_overflow,
        )

    @provide
    def engine(self, manager: DatabaseSessionManager) -> AsyncEngine:
        return manager.engine

    @provide(scope=Scope.REQUEST)
    async def session(self, manager: DatabaseSessionManager) -> AsyncGenerator[AsyncSession]:
        async with manager.session_scope() as session:
            yield session


class SecurityProvider(Provider):
    scope = Scope.APP

    @provide
    def jwt_validator(self, settings: ProductSettings) -> JwtValidator:
        return JwtValidator(
            jwks_url=settings.keycloak.jwks_url,
            issuer=settings.keycloak.issuer,
            audience=settings.keycloak.audience,
        )

    @provide
    def rate_limiter(self, settings: ProductSettings) -> RateLimiter:
        return RateLimiter(
            redis_client=None,
            default_limit=settings.rate_limit_per_minute,
        )


class KafkaProvider(Provider):
    scope = Scope.APP

    @provide
    def serializer(self) -> JsonEventSerializer:
        return JsonEventSerializer()

    @provide
    async def producer(self, settings: ProductSettings) -> OutboxPublisher:
        from aiokafka import AIOKafkaProducer as _AIOKafkaProducer
        from omnixys_kafka import AIOKafkaEventProducer

        raw = _AIOKafkaProducer(
            bootstrap_servers=settings.kafka.bootstrap_servers,
            client_id=settings.kafka.client_id,
            acks=settings.kafka.acks,
            max_retries=settings.kafka.retries,
        )
        await raw.start()
        return AIOKafkaEventProducer(producer=raw)


class OutboxProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def outbox_repository(self, session: AsyncSession) -> OutboxRepository:
        return OutboxRepository(session)

    @provide
    def outbox_processor(
        self,
        repository: OutboxRepository,
        publisher: OutboxPublisher,
    ) -> OutboxProcessor:
        return OutboxProcessor(repository, publisher)


class RepositoryProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def product_repository(self, session: AsyncSession) -> ProductRepository:
        return SqlAlchemyProductRepository(session)


class ServiceProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def product_read_service(
        self,
        repository: ProductRepository,
    ) -> ProductReadService:
        return ProductReadService(repository)

    @provide
    def product_write_service(
        self,
        repository: ProductRepository,
        outbox_repository: OutboxRepository,
    ) -> ProductWriteService:
        return ProductWriteService(repository, outbox_repository)


container = make_async_container(
    ConfigProvider(),
    DatabaseProvider(),
    SecurityProvider(),
    KafkaProvider(),
    OutboxProvider(),
    RepositoryProvider(),
    ServiceProvider(),
    FastapiProvider(),
)
