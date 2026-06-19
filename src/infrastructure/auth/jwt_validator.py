from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import cast

import httpx
from jose import jwk, jwt  # type: ignore[import-untyped]
from jose.exceptions import JOSEError, JWTError  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict

from src.config.settings import Settings
from src.shared.exceptions import TokenValidationError


class JwtClaims(BaseModel):
    model_config = ConfigDict(
        extra="allow",
    )

    sub: str
    aud: str | list[str]
    iss: str
    exp: int
    iat: int | None = None
    scope: str | None = None
    preferred_username: str | None = None
    email: str | None = None
    realm_access: dict[str, list[str]] | None = None
    resource_access: dict[str, dict[str, list[str]]] | None = None

    def claim(
        self,
        name: str,
    ) -> object | None:
        if name in self.__class__.model_fields:
            return cast(
                object | None,
                getattr(
                    self,
                    name,
                ),
            )

        if self.model_extra is None:
            return None

        return self.model_extra.get(
            name,
        )

    def get_roles(self) -> set[str]:
        roles: set[str] = set()

        if self.realm_access is not None:
            roles.update(
                self.realm_access.get(
                    "roles",
                    [],
                )
            )

        if self.resource_access is not None:
            for access in self.resource_access.values():
                roles.update(
                    access.get(
                        "roles",
                        [],
                    )
                )

        return roles

    def get_scope(self) -> set[str]:
        if self.scope is None:
            return set()

        return {
            item
            for item in self.scope.split()
            if item
        }


class JwtValidator:
    def __init__(
        self,
        settings: Settings,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._settings = settings
        self._client = client or httpx.AsyncClient()
        self._owns_client = client is None
        self._jwks_url = (
            f"{settings.keycloak_issuer}/protocol/openid-connect/certs"
        )
        self._jwks_by_kid: dict[str, dict[str, object]] = {}
        self._jwks_expires_at: datetime | None = None

    async def validate_token(
        self,
        token: str,
    ) -> JwtClaims:
        try:
            header = jwt.get_unverified_header(
                token,
            )
            kid = header.get(
                "kid",
            )
            algorithm = header.get(
                "alg",
                "RS256",
            )

            if not isinstance(
                kid,
                str,
            ):
                raise TokenValidationError(
                    "JWT header does not contain a key id.",
                )

            public_key = await self._public_key(
                kid=kid,
                algorithm=str(
                    algorithm,
                ),
            )

            payload = jwt.decode(
                token,
                public_key,
                algorithms=[
                    "RS256",
                ],
                audience=self._settings.keycloak_audience,
                issuer=self._settings.keycloak_issuer,
            )

            return JwtClaims.model_validate(
                payload,
            )
        except TokenValidationError:
            raise
        except (JOSEError, JWTError, httpx.HTTPError, ValueError) as exc:
            raise TokenValidationError(
                "Token validation failed.",
            ) from exc

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def _public_key(
        self,
        *,
        kid: str,
        algorithm: str,
    ) -> str:
        key_data = await self._jwk_for_kid(
            kid,
        )
        key = jwk.construct(
            key_data,
            algorithm,
        )
        return cast(
            str,
            key.to_pem().decode(
                "utf-8",
            ),
        )

    async def _jwk_for_kid(
        self,
        kid: str,
    ) -> dict[str, object]:
        if self._jwks_expired() or kid not in self._jwks_by_kid:
            await self._refresh_jwks()

        try:
            return self._jwks_by_kid[kid]
        except KeyError as exc:
            raise TokenValidationError(
                "JWT signing key was not found.",
            ) from exc

    def _jwks_expired(self) -> bool:
        return (
            self._jwks_expires_at is None
            or datetime.now(
                UTC,
            )
            >= self._jwks_expires_at
        )

    async def _refresh_jwks(self) -> None:
        response = await self._client.get(
            self._jwks_url,
        )
        response.raise_for_status()

        payload = response.json()
        keys = payload.get(
            "keys",
        )

        if not isinstance(
            keys,
            list,
        ):
            raise TokenValidationError(
                "JWKS response does not contain keys.",
            )

        jwks_by_kid: dict[str, dict[str, object]] = {}
        for item in keys:
            if not isinstance(
                item,
                dict,
            ):
                continue

            key = cast(
                dict[str, object],
                item,
            )
            kid = key.get(
                "kid",
            )

            if isinstance(
                kid,
                str,
            ):
                jwks_by_kid[kid] = key

        if not jwks_by_kid:
            raise TokenValidationError(
                "JWKS response does not contain usable keys.",
            )

        self._jwks_by_kid = jwks_by_kid
        self._jwks_expires_at = datetime.now(
            UTC,
        ) + timedelta(
            seconds=self._settings.keycloak_jwks_cache_ttl_seconds,
        )
