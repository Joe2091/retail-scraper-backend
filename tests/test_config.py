import pytest
from sqlalchemy.engine import make_url


@pytest.fixture
def settings_class(monkeypatch):
    with monkeypatch.context() as env:
        env.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        from retail_scraper_backend.core.config import Settings

    return Settings


def test_neon_dotenv_and_psycopg_urls(tmp_path, monkeypatch, settings_class):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("DATABASE_URL_UNPOOLED", raising=False)
    env = tmp_path / ".env"
    local = tmp_path / ".env.local"
    env.write_text("DATABASE_URL=postgresql://user:pass@old/db\n")
    local.write_text(
        "DATABASE_URL=postgresql://user:pass@pooler/db?sslmode=require\n"
        "DATABASE_URL_UNPOOLED=postgresql://user:pass@direct/db?sslmode=require\n"
        "NEON_BRANCH=production\n"
    )

    settings = settings_class(_env_file=(env, local))

    assert settings.sqlalchemy_url == make_url(
        "postgresql+psycopg://user:pass@pooler/db?sslmode=require"
    )
    assert settings.migration_url == make_url(
        "postgresql+psycopg://user:pass@direct/db?sslmode=require"
    )


def test_migration_url_falls_back_to_database_url(monkeypatch, settings_class):
    monkeypatch.delenv("DATABASE_URL_UNPOOLED", raising=False)
    settings = settings_class(
        database_url="postgres://user:pass@db/test", _env_file=None
    )

    assert settings.migration_url == make_url(
        "postgresql+psycopg://user:pass@db/test"
    )
