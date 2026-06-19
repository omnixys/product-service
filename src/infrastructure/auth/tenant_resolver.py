from __future__ import annotations

from uuid import UUID

from src.infrastructure.auth.jwt_validator import JwtClaims
from src.shared.exceptions import AuthorizationError


class TenantResolver:
    _claim_names = (
        "organization_id",
        "org_id",
        "tenant_id",
        "tenant",
    )

    def resolve_organization_id(
        self,
        claims: JwtClaims,
    ) -> UUID:
        for claim_name in self._claim_names:
            value = claims.claim(
                claim_name,
            )
            organization_id = self._parse_organization_id(
                value,
            )

            if organization_id is not None:
                return organization_id

        raise AuthorizationError(
            "Organization claim is missing.",
        )

    def _parse_organization_id(
        self,
        value: object | None,
    ) -> UUID | None:
        if isinstance(
            value,
            UUID,
        ):
            return value

        if isinstance(
            value,
            str,
        ):
            return UUID(
                value,
            )

        if isinstance(
            value,
            dict,
        ):
            nested_value = value.get(
                "id",
            )
            if isinstance(
                nested_value,
                str,
            ):
                return UUID(
                    nested_value,
                )

        return None
