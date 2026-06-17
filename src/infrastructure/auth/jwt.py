from __future__ import annotations

from pydantic import BaseModel, Field


class JwtClaims(BaseModel):
    sub: str

    preferred_username: str | None = None
    email: str | None = None

    aud: str | list[str]
    iss: str

    exp: int
    iat: int

    realm_access: dict[str, list[str]] | None = None

    resource_access: dict[str, dict[str, list[str]]] | None = None


    def get_roles(self) -> set[str]:
        roles: set[str] = set()

        if self.realm_access:
            roles.update(
                self.realm_access.get("roles", [])
            )

        return roles