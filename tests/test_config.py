import pytest

from app.config import Settings


def test_default_settings() -> None:
    settings = Settings()

    assert settings.database_url == "sqlite+aiosqlite:///./invoicepilot.db"
    assert settings.env == "development"
    assert settings.log_level == "INFO"


def test_environment_variable_overrides_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ENV", "testing")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings()

    assert settings.env == "testing"
    assert settings.log_level == "DEBUG"
