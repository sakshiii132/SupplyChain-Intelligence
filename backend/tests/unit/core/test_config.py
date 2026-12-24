import pytest
from app.core.config import Settings
from pydantic import ValidationError


def create_settings(**overrides):
    values = {
        "app_env": "development",
        "debug": False,
        "database_url": "postgresql+psycopg://test:test@localhost/test",
        "secret_key": "a" * 48,
    }
    values.update(overrides)
    return Settings(**values)


def test_valid_production_configuration():
    settings = create_settings(app_env="production", cors_origins=["https://supplychain.example.com"])

    assert settings.app_env == "production"
    assert settings.debug is False


def test_production_rejects_debug_mode():
    with pytest.raises(ValidationError, match="DEBUG must be false"):
        create_settings(app_env="production", debug=True)


def test_production_rejects_short_secret():
    with pytest.raises(ValidationError, match="at least 32 characters"):
        create_settings(app_env="production", secret_key="short-secret")


def test_production_rejects_placeholder_secret():
    with pytest.raises(ValidationError, match="cannot use a placeholder"):
        create_settings(
            app_env="production",
            secret_key="ci-test-secret-key-not-for-production-123456",
        )


def test_empty_secret_is_rejected():
    with pytest.raises(ValidationError, match="must not be empty"):
        create_settings(secret_key="   ")


def test_development_allows_debug_mode():
    settings = create_settings(app_env="development", debug=True)

    assert settings.debug is True

def test_development_allows_localhost_cors():
    settings = create_settings(
        cors_origins=["http://localhost:5173"]
    )

    assert settings.cors_origins == ["http://localhost:5173"]


def test_production_allows_https_cors():
    settings = create_settings(
        app_env="production",
        cors_origins=["https://supplychain.example.com"],
    )

    assert settings.cors_origins == ["https://supplychain.example.com"]


def test_cors_rejects_wildcard_origin():
    with pytest.raises(ValidationError, match="Wildcard CORS"):
        create_settings(cors_origins=["*"])


def test_cors_rejects_origin_with_path():
    with pytest.raises(ValidationError, match="Invalid CORS origin"):
        create_settings(cors_origins=["http://localhost:5173/dashboard"])


def test_production_rejects_http_cors_origin():
    with pytest.raises(ValidationError, match="must use HTTPS"):
        create_settings(
            app_env="production",
            cors_origins=["http://localhost:5173"],
        )
