from __future__ import annotations

import json
from uuid import uuid4

import pytest

from src.config.settings import Environment, Settings
from src.domain.events.product_created_event import ProductCreatedEvent
from src.infrastructure.kafka.mapper.domain_event_mapper import (
    DomainEventKafkaMapper,
)
from src.infrastructure.kafka.producer.aiokafka_event_producer import (
    AioKafkaEventProducer,
)
from src.infrastructure.kafka.producer.json_event_serializer import (
    JsonEventSerializer,
)


class FakeKafkaProducerClient:
    def __init__(self) -> None:
        self.started = False
        self.stopped = False
        self.sent: list[tuple[str, bytes, bytes | None]] = []

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.stopped = True

    async def send_and_wait(
        self,
        topic: str,
        value: bytes,
        key: bytes | None = None,
    ) -> object:
        self.sent.append(
            (
                topic,
                value,
                key,
            )
        )
        return object()


def _settings() -> Settings:
    return Settings.model_construct(
        service_name="product-service",
        environment=Environment.LOCAL,
        log_level="INFO",
        database_url="postgresql+asyncpg://product:product@localhost:5432/product",
        kafka_bootstrap_servers="localhost:9092",
        keycloak_url="http://localhost:8080",
        keycloak_realm="omnixys",
        keycloak_audience="product-service",
        keycloak_issuer="http://localhost:8080/realms/omnixys",
        keycloak_jwks_cache_ttl_seconds=900,
        valkey_url="redis://localhost:6379",
        otel_exporter_otlp_endpoint="http://localhost:4317",
        rate_limit_per_minute=100,
        organization_cookie_name="organization_id",
    )


def test_domain_event_mapper_maps_product_created_event() -> None:
    product_id = uuid4()
    organization_id = uuid4()
    event = ProductCreatedEvent(
        product_id=product_id,
        organization_id=organization_id,
    )

    message = DomainEventKafkaMapper().to_message(
        event,
    )

    assert message.topic == "product.created"
    assert message.key == str(
        product_id,
    )
    assert message.payload == {
        "product_id": product_id,
        "organization_id": organization_id,
    }


def test_json_event_serializer_serializes_uuid_and_datetime() -> None:
    event = ProductCreatedEvent(
        product_id=uuid4(),
        organization_id=uuid4(),
    )
    message = DomainEventKafkaMapper().to_message(
        event,
    )

    serialized = JsonEventSerializer().serialize(
        message.to_dict(),
    )

    payload = json.loads(
        serialized.decode(
            "utf-8",
        )
    )

    assert payload["event_type"] == "product.created"
    assert payload["payload"]["product_id"] == str(
        event.product_id,
    )
    assert payload["payload"]["organization_id"] == str(
        event.organization_id,
    )


@pytest.mark.asyncio
async def test_aiokafka_event_producer_publishes_mapped_event() -> None:
    client = FakeKafkaProducerClient()
    event = ProductCreatedEvent(
        product_id=uuid4(),
        organization_id=uuid4(),
    )
    producer = AioKafkaEventProducer(
        settings=_settings(),
        mapper=DomainEventKafkaMapper(),
        serializer=JsonEventSerializer(),
        producer_factory=lambda: client,
    )

    await producer.publish(
        event,
    )
    await producer.stop()

    assert client.started is True
    assert client.stopped is True
    assert len(client.sent) == 1

    topic, value, key = client.sent[0]
    payload = json.loads(
        value.decode(
            "utf-8",
        )
    )

    assert topic == "product.created"
    assert key == str(
        event.product_id,
    ).encode(
        "utf-8",
    )
    assert payload["event_type"] == "product.created"
