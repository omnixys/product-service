from __future__ import annotations

from dishka import make_async_container
from dishka.integrations.fastapi import FastapiProvider

from src.infrastructure.providers import (
    DatabaseProvider,
    KafkaProvider,
    RepositoryProvider,
    ServiceProvider,
    SettingsProvider,
)

container = make_async_container(
    SettingsProvider(),
    DatabaseProvider(),
    KafkaProvider(),
    RepositoryProvider(),
    ServiceProvider(),
    FastapiProvider(),
)
