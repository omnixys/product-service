from __future__ import annotations

from typing import Any

import httpx
import jwt
from fastapi import Cookie, Depends, HTTPException, status
from jwt import PyJWKClient

from src.config.settings import Settings, get_settings
from src.infrastructure.auth.jwt import JwtClaims
from src.shared.context.request_context import (
    RequestContext,
    set_request_context,
)
from src.shared.exceptions import TokenValidationError


class KeycloakAuthenticator:
    def __init__(
        self,
        settings: Settings,
    ) -> None:
        self._settings = settings

        self._jwks_url = (
            f"{settings.keycloak_issuer}"
            "/protocol/openid-connect/certs"
        )

        self._jwk_client = PyJWKClient(
            self._jwks_url,
        )

    def validate_token(
        self,
        token: str,
    ) -> JwtClaims:
        try:
            signing_key = self._jwk_client.get_signing_key_from_jwt(
                token,
            )

            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self._settings.keycloak_audience,
                issuer=self._settings.keycloak_issuer,
            )

            return JwtClaims.model_validate(payload)

        except Exception as exc:
            raise TokenValidationError(
                "Token validation failed."
            ) from exc


_authenticator: KeycloakAuthenticator | None = None


def initialize_keycloak(
    settings: Settings,
) -> None:
    global _authenticator

    if _authenticator is not None:
        return

    _authenticator = KeycloakAuthenticator(
        settings=settings,
    )


def get_authenticator() -> KeycloakAuthenticator:
    if _authenticator is None:
        raise RuntimeError(
            "Keycloak has not been initialized."
        )

    return _authenticator