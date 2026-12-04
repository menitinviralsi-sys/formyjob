from collections.abc import Iterator
import os

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db import session as database_session
from app.db.session import create_database_engine


@pytest.fixture
def postgres_engine() -> Iterator[Engine]:
    database_url = os.getenv("TUNTAS_TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TUNTAS_TEST_DATABASE_URL is not configured")

    url = make_url(database_url)
    assert url.drivername == "postgresql+psycopg"
    assert url.username == "tuntas_test"
    assert url.host == "127.0.0.1"
    assert url.port == 5433
    assert url.database == "TUNTAS_TEST"

    engine = create_database_engine(Settings(database_url=database_url, app_env="test"))
    try:
        yield engine
    finally:
        engine.dispose()


def test_postgres_connection_and_test_database_identity(postgres_engine: Engine) -> None:
    with postgres_engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
        database, user, server_version = connection.execute(
            text("SELECT current_database(), current_user, version()")
        ).one()

    assert database == "TUNTAS_TEST"
    assert user == "tuntas_test"
    assert server_version.startswith("PostgreSQL 19")


def test_sessions_are_isolated_and_transaction_failure_rolls_back(
    postgres_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    factory = sessionmaker(
        bind=postgres_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )
    monkeypatch.setattr(database_session, "SessionLocal", factory)

    first_dependency = database_session.get_db()
    second_dependency = database_session.get_db()
    first_session = next(first_dependency)
    second_session = next(second_dependency)

    assert first_session is not second_session
    assert first_session.execute(text("SELECT 1")).scalar_one() == 1
    assert second_session.execute(text("SELECT 1")).scalar_one() == 1

    with pytest.raises(StopIteration):
        next(first_dependency)
    with pytest.raises(StopIteration):
        next(second_dependency)
    assert postgres_engine.pool.checkedout() == 0

    failing_dependency = database_session.get_db()
    failing_session = next(failing_dependency)
    with pytest.raises(DBAPIError) as transaction_error:
        failing_session.execute(text("SELECT 1 / 0"))
    with pytest.raises(DBAPIError):
        failing_dependency.throw(transaction_error.value)

    assert postgres_engine.pool.checkedout() == 0
    with postgres_engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
