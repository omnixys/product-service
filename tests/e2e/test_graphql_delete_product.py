from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient

from tests.e2e.conftest import graphql_request


async def test_delete_product_mutation_removes_product(
    client: AsyncClient,
) -> None:
    suffix = uuid4().hex

    create_response = await graphql_request(
        client,
        query="""
        mutation CreateProduct($input: CreateProductInput!) {
          createProduct(inputData: $input) {
            id
          }
        }
        """,
        variables={
            "input": {
                "sku": f"E2E-DELETE-{suffix}",
                "name": "MacBook Pro",
                "slug": f"e2e-delete-{suffix}",
            },
        },
    )
    product_id = create_response.json()["data"]["createProduct"]["id"]

    delete_response = await graphql_request(
        client,
        query="""
        mutation DeleteProduct($productId: UUID!) {
          deleteProduct(productId: $productId)
        }
        """,
        variables={
            "productId": product_id,
        },
    )
    delete_payload = delete_response.json()

    assert delete_response.status_code == 200
    assert "errors" not in delete_payload
    assert delete_payload["data"]["deleteProduct"] is True

    query_response = await graphql_request(
        client,
        query="""
        query Product($productId: UUID!) {
          product(productId: $productId) {
            id
          }
        }
        """,
        variables={
            "productId": product_id,
        },
        token="tenant-a-read",
    )
    query_payload = query_response.json()

    assert query_response.status_code == 200
    assert "errors" in query_payload
    assert "was not found" in query_payload["errors"][0]["message"]
