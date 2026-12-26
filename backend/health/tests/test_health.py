import pytest
from django.db import DatabaseError, OperationalError
from rest_framework.test import APIClient

from health.services import HEALTH_ERROR, HEALTH_OK, check_database


@pytest.mark.django_db
def test_health_returns_ok_when_database_is_available() -> None:
    client = APIClient()

    response = client.get("/api/health/")

    assert response.status_code == 200
    assert response.json() == {"status": HEALTH_OK, "database": HEALTH_OK}


@pytest.mark.django_db
def test_health_returns_503_when_database_check_fails(monkeypatch) -> None:
    client = APIClient()

    monkeypatch.setattr("health.views.check_database", lambda: HEALTH_ERROR)

    response = client.get("/api/health/")

    assert response.status_code == 503
    assert response.json() == {"status": HEALTH_ERROR, "database": HEALTH_ERROR}


@pytest.mark.django_db
@pytest.mark.parametrize("exc_type", [OperationalError, DatabaseError])
def test_check_database_returns_error_on_database_failure(
    monkeypatch, exc_type: type[Exception]
) -> None:
    class BrokenCursor:
        def __enter__(self):
            raise exc_type("db down")

        def __exit__(self, exc_type, exc, tb):
            return False

    class BrokenConnection:
        def cursor(self):
            return BrokenCursor()

    monkeypatch.setattr("health.services.connections", {"default": BrokenConnection()})

    assert check_database() == HEALTH_ERROR
