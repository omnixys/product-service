from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient

from tests.e2e.conftest import graphql_request


async def test_create_product_mutation_creates_product(
    client: AsyncClient,
) -> None:
    suffix = uuid4().hex
    sku = f"E2E-CREATE-{suffix}"
    slug = f"e2e-create-{suffix}"

    create_response = await graphql_request(
        client,
        query="""
        mutation CreateProduct($input: CreateProductInput!) {
          createProduct(inputData: $input) {
            id
            sku
            name
          }
        }
        """,
        variables={
            "input": {
                "sku": sku,
                "name": "MacBook Pro",
                "slug": slug,
            },
        },
    )
    create_payload = create_response.json()

    assert create_response.status_code == 200
    assert "errors" not in create_payload
    assert create_payload["data"]["createProduct"]["sku"] == sku
    assert create_payload["data"]["createProduct"]["name"] == "MacBook Pro"

    query_response = await graphql_request(
        client,
        query="""
        query ProductBySku($sku: String!) {
          productBySku(sku: $sku) {
            id
            sku
            name
          }
        }
        """,
        variables={
            "sku": sku,
        },
        token="tenant-a-read",
    )
    query_payload = query_response.json()

    assert query_response.status_code == 200
    assert "errors" not in query_payload
    assert query_payload["data"]["productBySku"]["sku"] == sku
