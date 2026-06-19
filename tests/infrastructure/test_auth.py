from __future__ import annotations

from uuid import uuid4

import pytest

from src.infrastructure.auth.jwt_validator import JwtClaims
from src.infrastructure.auth.tenant_resolver import TenantResolver
from src.shared.exceptions import AuthorizationError


def test_jwt_claims_extract_roles_and_scope() -> None:
    claims = JwtClaims.model_validate(
        {
            "sub": "user-1",
            "aud": "product-service",
            "iss": "http://localhost:8080/realms/omnixys",
            "exp": 4_102_444_800,
            "scope": "openid profile product:write",
            "realm_access": {
                "roles": [
                    "admin",
                ],
            },
            "resource_access": {
                "product-service": {
                    "roles": [
                        "product-manager",
                    ],
                }
            },
        }
    )

    assert claims.get_roles() == {
        "admin",
        "product-manager",
    }
    assert claims.get_scope() == {
        "openid",
        "profile",
        "product:write",
    }


def test_tenant_resolver_reads_organization_id_claim() -> None:
    organization_id = uuid4()
    claims = JwtClaims.model_validate(
        {
            "sub": "user-1",
            "aud": "product-service",
            "iss": "http://localhost:8080/realms/omnixys",
            "exp": 4_102_444_800,
            "organization_id": str(
                organization_id,
            ),
        }
    )

    assert TenantResolver().resolve_organization_id(
        claims,
    ) == organization_id


def test_tenant_resolver_rejects_missing_organization_claim() -> None:
    claims = JwtClaims.model_validate(
        {
            "sub": "user-1",
            "aud": "product-service",
            "iss": "http://localhost:8080/realms/omnixys",
            "exp": 4_102_444_800,
        }
    )

    with pytest.raises(
        AuthorizationError,
    ):
        TenantResolver().resolve_organization_id(
            claims,
        )
