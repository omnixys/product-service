from __future__ import annotations

from prometheus_client import Counter, Histogram

HTTP_REQUESTS_TOTAL = Counter(
    name="http_requests_total",
    documentation="Total number of HTTP requests.",
    labelnames=(
        "method",
        "path",
        "status_code",
    ),
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    name="http_request_duration_seconds",
    documentation="HTTP request duration in seconds.",
    labelnames=(
        "method",
        "path",
    ),
)

GRAPHQL_OPERATIONS_TOTAL = Counter(
    name="graphql_operations_total",
    documentation="Total number of GraphQL operations.",
    labelnames=(
        "operation_name",
        "operation_type",
    ),
)

DATABASE_QUERY_DURATION_SECONDS = Histogram(
    name="database_query_duration_seconds",
    documentation="Database query duration.",
)

CACHE_HITS_TOTAL = Counter(
    name="cache_hits_total",
    documentation="Total cache hits.",
)

CACHE_MISSES_TOTAL = Counter(
    name="cache_misses_total",
    documentation="Total cache misses.",
)

KAFKA_PUBLISH_TOTAL = Counter(
    name="kafka_publish_total",
    documentation="Published Kafka events.",
    labelnames=(
        "topic",
    ),
)

KAFKA_PUBLISH_FAILURES_TOTAL = Counter(
    name="kafka_publish_failures_total",
    documentation="Failed Kafka publishes.",
    labelnames=(
        "topic",
    ),
)

RATE_LIMIT_BLOCKED_TOTAL = Counter(
    name="rate_limit_blocked_total",
    documentation="Rate-limited requests.",
)

AUTHENTICATION_FAILURES_TOTAL = Counter(
    name="authentication_failures_total",
    documentation="Authentication failures.",
)