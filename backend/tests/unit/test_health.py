from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db


client = TestClient(app)


def test_live_health():
    response = client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


class ReadySession:
    def execute(self, _statement):
        return self

    def scalar_one(self):
        return 1

    def commit(self):
        return None

    def rollback(self):
        return None


def ready_session():
    yield ReadySession()


def test_ready_health_success():
    app.dependency_overrides[get_db] = ready_session
    try:
        response = client.get("/api/v1/health/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}
    finally:
        app.dependency_overrides.clear()


class BrokenSession:
    def execute(self, _statement):
        raise RuntimeError("database unavailable")

    def commit(self):
        return None

    def rollback(self):
        return None


def broken_ready_session():
    yield BrokenSession()


def test_ready_health_failure():
    app.dependency_overrides[get_db] = broken_ready_session
    try:
        response = client.get("/api/v1/health/ready")
        assert response.status_code == 503
        assert response.json() == {"detail": "Database is unavailable"}
    finally:
        app.dependency_overrides.clear()
