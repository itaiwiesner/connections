import json

from django.core.management import call_command

from game.models import Puzzle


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


def test_load_puzzles_command_loads_a_valid_upload(tmp_path, db, capsys) -> None:
    path = tmp_path / "puzzles.json"
    path.write_text(json.dumps(valid_upload()))

    call_command("load_puzzles", str(path))

    assert Puzzle.objects.filter(date="2027-01-05").count() == 1


def test_load_puzzles_command_is_all_or_nothing(tmp_path, db, capsys) -> None:
    path = tmp_path / "puzzles.json"
    path.write_text(json.dumps([{"difficulty": "easy", "groups": []}]))

    call_command("load_puzzles", str(path))

    assert Puzzle.objects.count() == 0
    assert "Puzzle 0" in capsys.readouterr().err
