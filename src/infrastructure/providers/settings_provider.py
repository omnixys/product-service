from __future__ import annotations

from dishka import Provider, Scope, provide

from src.config.settings import Settings, load_settings


class SettingsProvider(Provider):
    scope = Scope.APP

    @provide
    def settings(self) -> Settings:
        return load_settings()
