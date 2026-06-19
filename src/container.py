from __future__ import annotations

from dishka import make_async_container
from dishka.integrations.fastapi import FastapiProvider

from src.infrastructure.providers import (
    DatabaseProvider,
    RepositoryProvider,
    ServiceProvider,
    SettingsProvider,
)

container = make_async_container(
    SettingsProvider(),
    DatabaseProvider(),
    RepositoryProvider(),
    ServiceProvider(),
    FastapiProvider(),
)
