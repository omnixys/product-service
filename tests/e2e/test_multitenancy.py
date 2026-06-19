from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient

from tests.e2e.conftest import graphql_request


async def test_tenant_b_cannot_query_tenant_a_product(
    client: AsyncClient,
) -> None:
    suffix = uuid4().hex

    create_response = await graphql_request(
        client,
        query="""
        mutation CreateProduct($input: CreateProductInput!) {
          createProduct(inputData: $input) {
            id
            sku
          }
        }
        """,
        variables={
            "input": {
                "sku": f"E2E-TENANT-{suffix}",
                "name": "MacBook Pro",
                "slug": f"e2e-tenant-{suffix}",
            },
        },
        token="tenant-a",
    )
    product_id = create_response.json()["data"]["createProduct"]["id"]

    tenant_b_response = await graphql_request(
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
        token="tenant-b",
    )
    payload = tenant_b_response.json()

    assert tenant_b_response.status_code == 200
    assert "errors" in payload
    assert "was not found" in payload["errors"][0]["message"]
