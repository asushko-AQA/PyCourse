from app.core.db import normalize_database_url


def test_normalize_postgres_urls_use_psycopg_driver() -> None:
    assert (
        normalize_database_url("postgresql://user:pass@host/db")
        == "postgresql+psycopg://user:pass@host/db"
    )
    assert (
        normalize_database_url("postgres://user:pass@host/db")
        == "postgresql+psycopg://user:pass@host/db"
    )


def test_normalize_sqlite_unchanged() -> None:
    url = "sqlite:////data/pycourse.db"
    assert normalize_database_url(url) == url