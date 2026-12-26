import pytest

from game.importer import UploadValidationError, parse_upload


def valid_upload() -> list[dict]:
    return [
        {
            "date": "2027-01-05",
            "difficulty": "medium",
            "groups": [
                {
                    "level": 1,
                    "title": "Fruits",
                    "words": ["APPLE", "MANGO", "PEAR", "FIG"],
                },
                {
                    "level": 2,
                    "title": "Planets",
                    "words": ["MARS", "VENUS", "SATURN", "NEPTUNE"],
                },
                {
                    "level": 3,
                    "title": "Chess pieces",
                    "words": ["KING", "ROOK", "BISHOP", "KNIGHT"],
                },
                {
                    "level": 4,
                    "title": "Fish",
                    "words": ["SWORD", "STAR", "JELLY", "CAT"],
                },
            ],
        }
    ]


def test_parse_upload_accepts_a_valid_published_puzzle() -> None:
    puzzles = parse_upload(valid_upload())

    assert len(puzzles) == 1
    assert puzzles[0].date is not None
    assert puzzles[0].difficulty == "medium"
    assert len(puzzles[0].groups) == 4


def test_parse_upload_accepts_a_draft_without_date() -> None:
    draft = [{**valid_upload()[0], "date": None}]
    puzzles = parse_upload(draft)
    assert puzzles[0].date is None


def test_parse_upload_rejects_a_puzzle_with_three_groups() -> None:
    upload = [{**valid_upload()[0], "groups": valid_upload()[0]["groups"][:3]}]
    with pytest.raises(UploadValidationError) as exc_info:
        parse_upload(upload)
    assert "0" in exc_info.value.errors


def test_parse_upload_rejects_duplicate_words_in_a_puzzle() -> None:
    upload = [
        {
            **valid_upload()[0],
            "groups": [
                {"level": 1, "title": "A", "words": ["APPLE", "APPLE", "PEAR", "FIG"]},
                {
                    "level": 2,
                    "title": "B",
                    "words": ["MARS", "VENUS", "SATURN", "NEPTUNE"],
                },
                {
                    "level": 3,
                    "title": "C",
                    "words": ["KING", "ROOK", "BISHOP", "KNIGHT"],
                },
                {"level": 4, "title": "D", "words": ["SWORD", "STAR", "JELLY", "CAT"]},
            ],
        }
    ]
    with pytest.raises(UploadValidationError) as exc_info:
        parse_upload(upload)
    assert "0" in exc_info.value.errors


def test_parse_upload_rejects_a_non_array() -> None:
    with pytest.raises(UploadValidationError):
        parse_upload({"date": "2027-01-05"})


@pytest.mark.django_db
def test_save_upload_rejects_a_date_before_tomorrow(tmp_path) -> None:
    from game.importer import UploadValidationError, save_upload

    upload = [{**valid_upload()[0], "date": "2026-12-26"}]
    with pytest.raises(UploadValidationError) as exc_info:
        save_upload(upload)
    assert "0" in exc_info.value.errors
    assert "date" in exc_info.value.errors["0"]


@pytest.mark.django_db
def test_save_upload_saves_a_draft_when_date_is_missing() -> None:
    from game.importer import save_upload
    from game.models import Puzzle

    upload = [{**valid_upload()[0], "date": None}]
    save_upload(upload)

    puzzle = Puzzle.objects.get()
    assert puzzle.date is None
    assert puzzle.is_published is False
    assert puzzle.groups.count() == 4


@pytest.mark.django_db
def test_save_upload_rejects_a_taken_date() -> None:
    from game.importer import save_upload
    from game.models import Puzzle

    Puzzle.objects.create(date="2027-01-05", is_published=True, difficulty="easy")
    upload = [{**valid_upload()[0], "date": "2027-01-05"}]
    with pytest.raises(UploadValidationError) as exc_info:
        save_upload(upload)
    assert "date" in exc_info.value.errors["0"]
