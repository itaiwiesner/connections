import pytest
from django.core.management import call_command

from game.clock import today_in_jerusalem
from game.models import Card, Group, Puzzle
from game.seed_data import SEED_PUZZLES
from game.validation import validate_published_puzzle


@pytest.mark.django_db
def test_seed_command_loads_eight_valid_puzzles_including_today() -> None:
    call_command("seed_puzzles")

    today = today_in_jerusalem()
    assert Puzzle.objects.filter(is_published=True).count() == len(SEED_PUZZLES)
    assert Puzzle.objects.filter(date=today).exists()

    for puzzle in Puzzle.objects.all():
        validate_published_puzzle(puzzle)
        assert puzzle.groups.count() == 4
        assert Card.objects.filter(puzzle=puzzle).count() == 16
        assert Group.objects.filter(puzzle=puzzle).count() == 4


@pytest.mark.django_db
def test_seed_command_is_idempotent() -> None:
    call_command("seed_puzzles")
    call_command("seed_puzzles")

    assert Puzzle.objects.count() == len(SEED_PUZZLES)
    assert Card.objects.count() == len(SEED_PUZZLES) * 16


@pytest.mark.django_db
def test_seed_puzzles_have_distinct_words_and_unique_dates() -> None:
    for entry in SEED_PUZZLES:
        words = [word for group in entry["groups"] for word in group["words"]]
        assert len(words) == 16
        assert len(set(words)) == 16
        assert [group["level"] for group in entry["groups"]] == [1, 2, 3, 4]
