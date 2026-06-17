from __future__ import annotations

import json
from typing import Any

from redis.asyncio import Redis

from src.config.settings import Settings


class ValkeyClient:
    def __init__(self, settings: Settings) -> None:
        self._client = Redis.from_url(
            settings.valkey_url,
            decode_responses=True,
            health_check_interval=30,
        )

    @property
    def client(self) -> Redis:
        return self._client

    async def ping(self) -> bool:
        return bool(await self._client.ping())

    async def get(self, key: str) -> str | None:
        value = await self._client.get(key)

        if value is None:
            return None

        return str(value)

    async def set(
        self,
        key: str,
        value: str,
        ttl_seconds: int | None = None,
    ) -> None:
        await self._client.set(
            key,
            value,
            ex=ttl_seconds,
        )

    async def delete(self, key: str) -> int:
        return int(await self._client.delete(key))

    async def exists(self, key: str) -> bool:
        return bool(await self._client.exists(key))

    async def close(self) -> None:
        await self._client.aclose()

    async def get_json(
        self,
        key: str,
    ) -> dict[str, Any] | None:
        value = await self.get(key)
    
        if value is None:
            return None
    
        return dict(json.loads(value))
    
    
    async def set_json(
        self,
        key: str,
        value: dict[str, Any],
        ttl_seconds: int | None = None,
    ) -> None:
        await self.set(
            key=key,
            value=json.dumps(value),
            ttl_seconds=ttl_seconds,
        )