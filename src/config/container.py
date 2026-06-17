from __future__ import annotations

from dataclasses import dataclass

from src.config.settings import Settings
from src.infrastructure.auth.keycloak import (
    initialize_keycloak,
)
from src.infrastructure.cache.valkey import ValkeyClient
from src.infrastructure.database.session import (
    initialize_database,
)
from src.infrastructure.logging.config import (
    configure_logging,
)


@dataclass(slots=True)
class ApplicationContainer:
    settings: Settings
    valkey: ValkeyClient


_container: ApplicationContainer | None = None


def initialize_container(
    settings: Settings,
) -> ApplicationContainer:
    global _container

    if _container is not None:
        return _container

    configure_logging(settings)

    initialize_database(settings)

    initialize_keycloak(settings)

    valkey = ValkeyClient(
        settings=settings,
    )

    _container = ApplicationContainer(
        settings=settings,
        valkey=valkey,
    )

    return _container


def get_container() -> ApplicationContainer:
    if _container is None:
        raise RuntimeError(
            "Application container has not been initialized."
        )

    return _container


async def shutdown_container() -> None:
    global _container

    if _container is None:
        return

    await _container.valkey.close()

    _container = None