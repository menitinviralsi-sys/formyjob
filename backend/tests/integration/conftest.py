import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, Engine, inspect, text
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.db.base import Base
from app.db.session import create_database_engine


EXPECTED_MODEL_TABLES = {
    "users",
    "personal_workspaces",
    "team_workspaces",
    "workspace_members",
    "workspace_admin_scopes",
    "matters",
    "matter_collaborators",
    "tasks",
    "follow_ups",
    "activity_logs",
    "personal_workspace_access_grants",
    "sync_operations",
    "sync_conflicts",
    "idempotency_records",
    "entity_revisions",
    "auth_refresh_sessions",
    "auth_login_attempts",
    "registration_otp_challenges",
    "otp_identifier_limits",
    "otp_verification_grants",
    "user_invitations",
    "user_invitation_scopes",
}


@pytest.fixture(scope="session")
def model_test_engine() -> Iterator[Engine]:
    database_url = os.getenv("TUNTAS_TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TUNTAS_TEST_DATABASE_URL is not configured")

    url = make_url(database_url)
    if (
        url.drivername != "postgresql+psycopg"
        or url.username != "tuntas_test"
        or url.host != "127.0.0.1"
        or url.port != 5433
        or url.database != "TUNTAS_TEST"
    ):
        pytest.fail("Schema tests require the isolated TUNTAS_TEST PostgreSQL target")

    engine = create_database_engine(Settings(database_url=database_url, app_env="test"))
    try:
        with engine.connect() as connection:
            database, user, server_version = connection.execute(
                text("SELECT current_database(), current_user, version()")
            ).one()
        if database != "TUNTAS_TEST" or user != "tuntas_test":
            pytest.fail("Connected database identity does not match the test target")
        if not server_version.startswith("PostgreSQL 19"):
            pytest.fail("Schema tests require PostgreSQL 19")
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(scope="session")
def model_test_schema(model_test_engine: Engine) -> Iterator[None]:
    if set(Base.metadata.tables) != EXPECTED_MODEL_TABLES:
        pytest.fail("Model metadata does not contain the expected tables")

    existing_tables = set(inspect(model_test_engine).get_table_names())
    if "alembic_version" in existing_tables:
        if existing_tables - {"alembic_version"} != EXPECTED_MODEL_TABLES:
            pytest.fail("Migrated test schema does not contain exactly the model tables")
        with model_test_engine.connect() as connection:
            revision = connection.scalar(text("SELECT version_num FROM alembic_version"))
        if not revision:
            pytest.fail("Alembic test schema does not have an applied revision")
        yield
        return

    try:
        Base.metadata.drop_all(model_test_engine, checkfirst=True)
        Base.metadata.create_all(model_test_engine)
        yield
    finally:
        Base.metadata.drop_all(model_test_engine)
        remaining_tables = set(inspect(model_test_engine).get_table_names())
        if remaining_tables:
            pytest.fail("Model test tables were not completely removed")


@pytest.fixture
def model_test_connection(
    model_test_engine: Engine,
    model_test_schema: None,
) -> Iterator[Connection]:
    with model_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            yield connection
        finally:
            transaction.rollback()
