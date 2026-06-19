from __future__ import annotations

from httpx import AsyncClient

from tests.e2e.conftest import auth_headers, graphql_request


async def test_graphql_missing_token_returns_401(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/graphql",
        json={
            "query": "query { products(page: 1, size: 20) { total } }",
        },
    )

    assert response.status_code == 401


async def test_graphql_invalid_token_returns_401(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/graphql",
        json={
            "query": "query { products(page: 1, size: 20) { total } }",
        },
        headers=auth_headers(
            "invalid",
        ),
    )

    assert response.status_code == 401


async def test_graphql_valid_token_returns_200(
    client: AsyncClient,
) -> None:
    response = await graphql_request(
        client,
        query="query { products(page: 1, size: 20) { total } }",
        token="tenant-a-read",
    )

    assert response.status_code == 200
    assert "errors" not in response.json()


async def test_graphql_missing_scope_returns_403(
    client: AsyncClient,
) -> None:
    response = await graphql_request(
        client,
        query="query { products(page: 1, size: 20) { total } }",
        token="tenant-a-noscope",
    )

    assert response.status_code == 403
