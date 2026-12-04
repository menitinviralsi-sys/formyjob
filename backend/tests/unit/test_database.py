from app.db.base import Base
from app.db.session import SessionLocal, engine


def test_engine_uses_postgresql_psycopg():
    assert engine.url.get_backend_name() == "postgresql"
    assert engine.url.get_driver_name() == "psycopg"
    assert engine.pool is not None


def test_session_factory_creates_session():
    session = SessionLocal()
    try:
        assert session.is_active
    finally:
        session.close()


def test_declarative_base_exists():
    assert Base.metadata is not None
