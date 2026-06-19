from __future__ import annotations

from enum import StrEnum


class ProductEventTopic(StrEnum):
    CREATED = "product.created"
    UPDATED = "product.updated"
    DELETED = "product.deleted"


_PRODUCT_EVENT_TOPICS: frozenset[str] = frozenset(
    topic.value for topic in ProductEventTopic
)


def topic_for_event_type(
    event_type: str,
) -> str:
    if event_type not in _PRODUCT_EVENT_TOPICS:
        raise ValueError(
            f"Unsupported product event type [{event_type}].",
        )

    return event_type
