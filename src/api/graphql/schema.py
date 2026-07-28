from __future__ import annotations

import strawberry

from src.api.graphql.mutations.product_mutation import (
    ProductMutation,
)
from src.api.graphql.queries.product_query import (
    ProductQuery,
)


@strawberry.type
class Query(
    ProductQuery,
):
    pass


@strawberry.type
class Mutation(
    ProductMutation,
):
    pass


schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
)
