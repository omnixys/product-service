from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Any
from uuid import UUID

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncEngine

import src.infrastructure.database.models as database_models
from src.infrastructure.auth.jwt_validator import JwtClaims
from src.infrastructure.auth.tenant_resolver import TenantResolver
from src.infrastructure.database.base import Base
from src.infrastructure.database.models.product_attribute_model import (
    ProductAttributeModel,
)
from src.infrastructure.database.models.product_model import ProductModel
from src.infrastructure.outbox.models.outbox_message_model import (
    OutboxMessageModel,
)
from src.main import app
from src.shared.exceptions import TokenValidationError

TENANT_A_ID = UUID(
    "00000000-0000-0000-0000-00000000000a",
)
TENANT_B_ID = UUID(
    "00000000-0000-0000-0000-00000000000b",
)
E2E_TENANT_IDS = (
    TENANT_A_ID,
    TENANT_B_ID,
)


class FakeJwtValidator:
    async def validate_token(
        self,
        token: str,
    ) -> JwtClaims:
        claims = {
            "tenant-a": self._claims(
                subject="user-a",
                organization_id=TENANT_A_ID,
                scope="product:read product:write",
            ),
            "tenant-a-read": self._claims(
                subject="user-a",
                organization_id=TENANT_A_ID,
                scope="product:read",
            ),
            "tenant-a-noscope": self._claims(
                subject="user-a",
                organization_id=TENANT_A_ID,
                scope="openid",
            ),
            "tenant-b": self._claims(
                subject="user-b",
                organization_id=TENANT_B_ID,
                scope="product:read product:write",
            ),
        }.get(
            token,
        )

        if claims is None:
            raise TokenValidationError(
                "Token validation failed.",
            )

        return JwtClaims.model_validate(
            claims,
        )

    def _claims(
        self,
        *,
        subject: str,
        organization_id: UUID,
        scope: str,
    ) -> dict[str, object]:
        return {
            "sub": subject,
            "aud": "product-service",
            "iss": "http://localhost:8080/realms/omnixys",
            "exp": 4_102_444_800,
            "iat": 1_704_067_200,
            "scope": scope,
            "organization_id": str(
                organization_id,
            ),
            "realm_access": {
                "roles": [
                    "product-user",
                ],
            },
        }


@pytest.fixture(autouse=True)
def configure_e2e_auth() -> None:
    app.state.jwt_validator = FakeJwtValidator()
    app.state.tenant_resolver = TenantResolver()


@pytest_asyncio.fixture(autouse=True)
async def e2e_database(
    engine: AsyncEngine,
) -> AsyncGenerator[None]:
    _registered_models = database_models.__all__

    async with engine.begin() as connection:
        await connection.run_sync(
            Base.metadata.create_all,
        )

    await _clean_e2e_data(
        engine,
    )

    yield

    await _clean_e2e_data(
        engine,
    )


async def _clean_e2e_data(
    engine: AsyncEngine,
) -> None:
    async with engine.begin() as connection:
        await connection.execute(
            delete(
                OutboxMessageModel,
            ).where(
                OutboxMessageModel.aggregate_type == "Product",
            )
        )
        await connection.execute(
            delete(
                ProductAttributeModel,
            ).where(
                ProductAttributeModel.organization_id.in_(
                    E2E_TENANT_IDS,
                )
            )
        )
        await connection.execute(
            delete(
                ProductModel,
            ).where(
                ProductModel.organization_id.in_(
                    E2E_TENANT_IDS,
                )
            )
        )


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient]:
    transport = ASGITransport(
        app=app,
    )
    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as async_client:
        yield async_client


def auth_headers(
    token: str = "tenant-a",
) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
    }


async def graphql_request(
    client: AsyncClient,
    *,
    query: str,
    variables: dict[str, object] | None = None,
    token: str = "tenant-a",
) -> Response:
    payload: dict[str, Any] = {
        "query": query,
    }
    if variables is not None:
        payload["variables"] = variables

    return await client.post(
        "/graphql",
        json=payload,
        headers=auth_headers(
            token,
        ),
    )
