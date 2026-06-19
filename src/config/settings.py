from __future__ import annotations

from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ------------------------------------------------------------------
    # Service
    # ------------------------------------------------------------------

    service_name: str = Field(
        default="product-service",
        alias="SERVICE_NAME",
    )

    environment: Environment = Field(
        default=Environment.LOCAL,
        alias="ENVIRONMENT",
    )

    log_level: str = Field(
        default="INFO",
        alias="LOG_LEVEL",
    )

    # ------------------------------------------------------------------
    # Database
    # ------------------------------------------------------------------

    database_url: str = Field(
        alias="DATABASE_URL",
    )

    # ------------------------------------------------------------------
    # Kafka
    # ------------------------------------------------------------------

    kafka_bootstrap_servers: str = Field(
        alias="KAFKA_BOOTSTRAP_SERVERS",
    )

    # ------------------------------------------------------------------
    # Keycloak
    # ------------------------------------------------------------------

    keycloak_url: str = Field(
        alias="KEYCLOAK_URL",
    )

    keycloak_realm: str = Field(
        alias="KEYCLOAK_REALM",
    )

    keycloak_audience: str = Field(
        alias="KEYCLOAK_AUDIENCE",
    )

    keycloak_issuer: str = Field(
        alias="KEYCLOAK_ISSUER",
    )

    keycloak_jwks_cache_ttl_seconds: int = Field(
        default=900,
        alias="KEYCLOAK_JWKS_CACHE_TTL_SECONDS",
    )

    # ------------------------------------------------------------------
    # Valkey
    # ------------------------------------------------------------------

    valkey_url: str = Field(
        alias="VALKEY_URL",
    )

    # ------------------------------------------------------------------
    # OpenTelemetry
    # ------------------------------------------------------------------

    otel_exporter_otlp_endpoint: str = Field(
        alias="OTEL_EXPORTER_OTLP_ENDPOINT",
    )

    # ------------------------------------------------------------------
    # Rate Limiting
    # ------------------------------------------------------------------

    rate_limit_per_minute: int = Field(
        default=100,
        alias="RATE_LIMIT_PER_MINUTE",
    )

    # ------------------------------------------------------------------
    # MinIO (Optional)
    # ------------------------------------------------------------------

    minio_endpoint: str | None = Field(
        default=None,
        alias="MINIO_ENDPOINT",
    )

    minio_access_key: str | None = Field(
        default=None,
        alias="MINIO_ACCESS_KEY",
    )

    minio_secret_key: str | None = Field(
        default=None,
        alias="MINIO_SECRET_KEY",
    )

    minio_bucket: str | None = Field(
        default=None,
        alias="MINIO_BUCKET",
    )

    organization_cookie_name: str = Field(
        default="organization_id",
        alias="ORGANIZATION_COOKIE_NAME",
    )

    # ------------------------------------------------------------------
    # Helper Properties
    # ------------------------------------------------------------------

    @property
    def is_local(self) -> bool:
        return self.environment is Environment.LOCAL

    @property
    def is_development(self) -> bool:
        return self.environment is Environment.DEVELOPMENT

    @property
    def is_staging(self) -> bool:
        return self.environment is Environment.STAGING

    @property
    def is_production(self) -> bool:
        return self.environment is Environment.PRODUCTION


def load_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


def get_settings() -> Settings:
    return load_settings()
