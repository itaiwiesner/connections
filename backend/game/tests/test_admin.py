import pytest
from django.contrib.auth import get_user_model
from django.core import checks
from django.test import Client

from game.clock import today_in_jerusalem
from game.models import Puzzle


@pytest.fixture
def admin_client(db) -> Client:
    User = get_user_model()
    user = User.objects.create_user(username="staff", password="pw", is_staff=True)
    client = Client()
    client.force_login(user)
    return client


def test_check_warns_about_upcoming_days_without_puzzle(db) -> None:
    messages = checks.run_checks()
    assert any("No puzzle for" in str(message) for message in messages)


def test_check_skips_database_errors(monkeypatch) -> None:
    from django.db import ProgrammingError

    from game import checks as game_checks

    def fail(*args, **kwargs):
        raise ProgrammingError('relation "game_puzzle" does not exist')

    monkeypatch.setattr(game_checks.Puzzle.objects, "filter", fail)
    assert game_checks.check_upcoming_days_without_puzzle() == []


def test_today_puzzle_is_read_only_in_the_admin(admin_client: Client) -> None:
    today = today_in_jerusalem()
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    response = admin_client.get(f"/admin/game/puzzle/{puzzle.id}/change/")
    assert response.status_code == 403


def test_future_puzzle_is_editable_in_the_admin(admin_client: Client, db) -> None:
    from datetime import timedelta

    future = today_in_jerusalem() + timedelta(days=1)
    puzzle = Puzzle.objects.create(date=future, is_published=True, difficulty="easy")
    response = admin_client.get(f"/admin/game/puzzle/{puzzle.id}/change/")
    assert response.status_code == 200


def valid_upload() -> list[dict]:
    return [
        {
            "date": "2027-01-05",
            "difficulty": "medium",
            "groups": [
                {"level": 1, "title": "Fruits", "words": ["A1", "A2", "A3", "A4"]},
                {"level": 2, "title": "Planets", "words": ["B1", "B2", "B3", "B4"]},
                {"level": 3, "title": "Chess", "words": ["C1", "C2", "C3", "C4"]},
                {"level": 4, "title": "Fish", "words": ["D1", "D2", "D3", "D4"]},
            ],
        }
    ]


def test_changelist_filter_by_status(admin_client: Client, db) -> None:
    from datetime import timedelta

    today = today_in_jerusalem()
    Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="easy"
    )
    Puzzle.objects.create(difficulty="easy")

    response = admin_client.get("/admin/game/puzzle/")
    assert response.status_code == 200
    assert b"Preview" in response.content

    response = admin_client.get("/admin/game/puzzle/", {"puzzle_status": "draft"})
    body = response.content.decode()
    assert "Drafts" in body


def test_preview_shows_the_groups_of_a_draft(admin_client: Client, db) -> None:
    from game.models import Card, Group

    puzzle = Puzzle.objects.create(difficulty="easy")
    group = Group.objects.create(puzzle=puzzle, title="Fruits", color_level=1)
    Card.objects.create(puzzle=puzzle, group=group, text="A1")
    Card.objects.create(puzzle=puzzle, group=group, text="A2")
    Card.objects.create(puzzle=puzzle, group=group, text="A3")
    Card.objects.create(puzzle=puzzle, group=group, text="A4")

    response = admin_client.get(f"/admin/game/puzzle/{puzzle.id}/preview/")

    assert response.status_code == 200
    assert b"A1" in response.content


def test_upload_view_loads_a_valid_json_file(admin_client: Client, db) -> None:
    import json

    from django.core.files.uploadedfile import SimpleUploadedFile

    from game.models import Puzzle

    file = SimpleUploadedFile(
        "puzzles.json",
        json.dumps(valid_upload()).encode(),
        content_type="application/json",
    )
    response = admin_client.post("/admin/game/puzzle/upload/", {"file": file})

    assert response.status_code == 302
    assert Puzzle.objects.filter(date="2027-01-05").count() == 1


def test_upload_view_reports_validation_errors(admin_client: Client, db) -> None:
    import json

    from django.core.files.uploadedfile import SimpleUploadedFile

    from game.models import Puzzle

    bad = [{"date": "2026-12-26", "difficulty": "easy", "groups": []}]
    file = SimpleUploadedFile(
        "puzzles.json", json.dumps(bad).encode(), content_type="application/json"
    )
    response = admin_client.post("/admin/game/puzzle/upload/", {"file": file})

    assert response.status_code == 302
    assert Puzzle.objects.count() == 0


def test_changelist_shows_upcoming_missing_warning(admin_client: Client, db) -> None:
    response = admin_client.get("/admin/game/puzzle/")
    assert response.status_code == 200
    assert b"Missing puzzles for" in response.content
    assert b"Upload puzzles" in response.content
