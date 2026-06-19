from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient

from tests.e2e.conftest import graphql_request


async def test_update_product_mutation_updates_product_name(
    client: AsyncClient,
) -> None:
    suffix = uuid4().hex
    sku = f"E2E-UPDATE-{suffix}"

    create_response = await graphql_request(
        client,
        query="""
        mutation CreateProduct($input: CreateProductInput!) {
          createProduct(inputData: $input) {
            id
            name
          }
        }
        """,
        variables={
            "input": {
                "sku": sku,
                "name": "MacBook Pro",
                "slug": f"e2e-update-{suffix}",
            },
        },
    )
    product = create_response.json()["data"]["createProduct"]

    update_response = await graphql_request(
        client,
        query="""
        mutation UpdateProduct($input: UpdateProductInput!) {
          updateProduct(inputData: $input) {
            id
            name
          }
        }
        """,
        variables={
            "input": {
                "productId": product["id"],
                "name": "MacBook Pro M5",
            },
        },
    )
    update_payload = update_response.json()

    assert update_response.status_code == 200
    assert "errors" not in update_payload
    assert product["name"] == "MacBook Pro"
    assert update_payload["data"]["updateProduct"]["name"] == "MacBook Pro M5"
