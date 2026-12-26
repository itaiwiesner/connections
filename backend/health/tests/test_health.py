import pytest
from rest_framework.test import APIClient

from health.services import HEALTH_ERROR, HEALTH_OK


@pytest.mark.django_db
def test_health_returns_ok_when_database_is_available() -> None:
    client = APIClient()

    response = client.get("/api/health/")

    assert response.status_code == 200
    assert response.json() == {"status": HEALTH_OK, "database": HEALTH_OK}


@pytest.mark.django_db
def test_health_returns_503_when_database_is_unavailable(monkeypatch) -> None:
    client = APIClient()

    def unavailable_database() -> str:
        return HEALTH_ERROR

    monkeypatch.setattr("health.views.check_database", unavailable_database)

    response = client.get("/api/health/")

    assert response.status_code == 503
    assert response.json() == {"status": HEALTH_ERROR, "database": HEALTH_ERROR}
