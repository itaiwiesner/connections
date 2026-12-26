from datetime import date, timedelta

import pytest
from django.db import IntegrityError, transaction

from game.clock import today_in_jerusalem
from game.domain import Difficulty, GameStatus, GuessResult
from game.models import Card, Game, Group, Guess, Puzzle
from game.validation import PuzzleValidationError, validate_published_puzzle
from players.models import Player


def create_puzzle(puzzle_date: date | None = None, *, published: bool = True) -> Puzzle:
    return Puzzle.objects.create(
        date=puzzle_date,
        is_published=published,
        difficulty=Difficulty.EASY if published else "",
    )


def add_group_with_cards(puzzle: Puzzle, level: int, words: list[str]) -> Group:
    group = Group.objects.create(
        puzzle=puzzle, title=f"Group {level}", color_level=level
    )
    Card.objects.bulk_create(
        [Card(puzzle=puzzle, group=group, text=word) for word in words]
    )
    return group


@pytest.mark.django_db
def test_drafts_can_share_a_null_date_but_published_dates_are_unique() -> None:
    create_puzzle(None, published=False)
    create_puzzle(None, published=False)
    create_puzzle(date(2027, 1, 1))

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            create_puzzle(date(2027, 1, 1))


@pytest.mark.django_db
def test_database_enforces_group_colors_and_card_texts_within_puzzle() -> None:
    puzzle = create_puzzle(date(2027, 1, 2))
    add_group_with_cards(puzzle, 1, ["ONE", "TWO", "THREE", "FOUR"])

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Group.objects.create(puzzle=puzzle, title="Dup", color_level=1)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            group = Group.objects.create(puzzle=puzzle, title="Dup", color_level=2)
            Card(puzzle=puzzle, group=group, text="ONE").save()

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Group.objects.create(puzzle=puzzle, title="Bad", color_level=5)


@pytest.mark.django_db
def test_card_save_derives_puzzle_from_group() -> None:
    puzzle = create_puzzle(None, published=False)
    group = Group.objects.create(puzzle=puzzle, title="G", color_level=1)

    Card(group=group, text="WORD").save()
    assert Card.objects.get(text="WORD").puzzle_id == puzzle.id


@pytest.mark.django_db
def test_published_puzzle_requires_date_and_difficulty() -> None:
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Puzzle.objects.create(is_published=True, difficulty="", date=None)


@pytest.mark.django_db
def test_database_enforces_one_game_per_player_and_unique_sorted_guess() -> None:
    puzzle = create_puzzle(date(2027, 1, 3))
    player = Player.objects.create()
    game = Game.objects.create(player=player, puzzle=puzzle)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Game.objects.create(player=player, puzzle=puzzle)

    Guess.objects.create(game=game, card_ids=[1, 2, 3, 4], result=GuessResult.INCORRECT)
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Guess.objects.create(
                game=game, card_ids=[1, 2, 3, 4], result=GuessResult.INCORRECT
            )


@pytest.mark.django_db
def test_game_finished_at_matches_status_and_mistakes_are_bounded() -> None:
    puzzle = create_puzzle(date(2027, 1, 4))
    player = Player.objects.create()

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Game.objects.create(player=player, puzzle=puzzle, status=GameStatus.WON)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Game.objects.create(player=player, puzzle=puzzle, mistakes=5)


@pytest.mark.django_db
def test_validate_published_puzzle_reports_all_errors() -> None:
    puzzle = create_puzzle(date(2027, 1, 5))
    add_group_with_cards(puzzle, 1, ["ONE", "TWO"])

    with pytest.raises(PuzzleValidationError) as exc_info:
        validate_published_puzzle(puzzle)

    assert "groups" in exc_info.value.errors
    assert "groups[1].words" in exc_info.value.errors


@pytest.mark.django_db
def test_validate_published_puzzle_accepts_four_groups_of_four_unique_words() -> None:
    puzzle = create_puzzle(today_in_jerusalem() + timedelta(days=1))
    for level in range(1, 5):
        add_group_with_cards(puzzle, level, [f"W{level}{i}" for i in range(4)])

    validate_published_puzzle(puzzle)
