from __future__ import annotations

from httpx import AsyncClient

from tests.e2e.conftest import graphql_request


async def test_products_query_returns_page_structure(
    client: AsyncClient,
) -> None:
    response = await graphql_request(
        client,
        query="""
        query {
          products(page: 1, size: 20) {
            total
            items {
              id
              sku
              name
            }
          }
        }
        """,
        token="tenant-a-read",
    )

    payload = response.json()

    assert response.status_code == 200
    assert "errors" not in payload
    assert isinstance(
        payload["data"]["products"]["total"],
        int,
    )
    assert isinstance(
        payload["data"]["products"]["items"],
        list,
    )
