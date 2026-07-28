from __future__ import annotations

from typing import Any

from omnixys_config.settings import AppSettings, CoreSettings
from pydantic import Field, field_validator
from pydantic_settings import SettingsConfigDict


class ProductCoreSettings(CoreSettings):
    internal_api_key: str = ""


class ProductSettings(AppSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    core: ProductCoreSettings = ProductCoreSettings()
    cors_allowed_origins: list[str] = Field(default_factory=list)
    cors_allow_credentials: bool = Field(default=True)
    cors_allowed_methods: list[str] = Field(default_factory=lambda: ["GET", "POST", "OPTIONS"])
    cors_allowed_headers: list[str] = Field(
        default_factory=lambda: ["Authorization", "Content-Type", "X-Correlation-ID", "X-Request-ID"],
    )
    rate_limit_per_minute: int = 100

    @field_validator("cors_allowed_origins", "cors_allowed_methods", "cors_allowed_headers", mode="before")
    @classmethod
    def _parse_csv_list(cls, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        if isinstance(value, list):
            return [str(item) for item in value]
        raise TypeError("Expected comma-separated string or list.")


def load_settings() -> ProductSettings:
    return ProductSettings()


def get_settings() -> ProductSettings:
    return load_settings()
