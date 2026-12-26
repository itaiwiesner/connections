from datetime import date, datetime, timedelta
from itertools import combinations

import pytest

from game.domain import (
    DuplicateGuess,
    GameOver,
    GameStatus,
    GuessResult,
    InvalidGuess,
    PuzzleNotFound,
)
from game.models import Card, Game, Group, Guess, Puzzle
from game.services import get_puzzle_state, get_today_state, submit_guess
from players.models import Player


def card_ids_of(group: Group) -> list[int]:
    return list(group.cards.order_by("id").values_list("id", flat=True))


def distinct_wrong_guesses(puzzle: Puzzle, count: int) -> list[list[int]]:
    """`count` distinct incorrect guesses: two cards from each of two groups."""
    first = card_ids_of(puzzle.groups.get(color_level=1))
    second = card_ids_of(puzzle.groups.get(color_level=2))[:2]
    return [list(pair) + second for pair in list(combinations(first, 2))[:count]]


@pytest.mark.django_db
def test_get_today_state_creates_game_and_hides_solution(
    player: Player, today: date
) -> None:
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="medium")
    group = Group.objects.create(puzzle=puzzle, title="Secret", color_level=1)
    Card.objects.bulk_create(
        [Card(puzzle=puzzle, group=group, text=f"C{i}") for i in range(4)]
    )

    state = get_today_state(player, today=today)

    assert state.puzzle == puzzle
    assert len(state.cards) == 4
    assert state.game.status == GameStatus.PLAYING
    assert state.game.mistakes == 0
    assert state.game.solved_groups == []
    assert state.game.guesses == []
    assert state.game.solution is None
    assert "Secret" not in repr(state.cards)
    assert Game.objects.filter(player=player, puzzle=puzzle).count() == 1


@pytest.mark.django_db
def test_get_puzzle_state_rejects_unavailable_puzzles(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    draft = Puzzle.objects.create(is_published=False)
    future = Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="hard"
    )

    with pytest.raises(PuzzleNotFound):
        get_puzzle_state(player, draft.id, today=today)
    with pytest.raises(PuzzleNotFound):
        get_puzzle_state(player, future.id, today=today)
    with pytest.raises(PuzzleNotFound):
        get_puzzle_state(player, 999999, today=today)
    with pytest.raises(PuzzleNotFound):
        get_today_state(player, today=today + timedelta(days=5))


@pytest.mark.django_db
def test_get_puzzle_state_reuses_existing_game(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    game = Game.objects.create(player=player, puzzle=puzzle_with_groups, mistakes=2)

    state = get_puzzle_state(player, puzzle_with_groups.id, today=today)

    assert state.game.status == game.status
    assert state.game.mistakes == game.mistakes


@pytest.mark.django_db
def test_correct_guess_persists_and_reports_solved_group(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    cards = card_ids_of(puzzle_with_groups.groups.get(color_level=2))

    outcome = submit_guess(player, puzzle_with_groups.id, cards, today=today)

    assert outcome.result == GuessResult.CORRECT
    assert outcome.state.game.status == GameStatus.PLAYING
    assert outcome.state.game.mistakes == 0
    assert [(g.color_level, g.title) for g in outcome.state.game.solved_groups] == [
        (2, "Group 2")
    ]
    assert outcome.state.game.solution is None
    assert Guess.objects.get(game__player=player).card_ids == sorted(cards)


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("result", "expected_mistakes"),
    [
        (GuessResult.ONE_AWAY, 1),
        (GuessResult.INCORRECT, 1),
    ],
)
def test_mistake_guesses_increment_mistakes_and_solve_nothing(
    player: Player,
    today: date,
    puzzle_with_groups: Puzzle,
    result: GuessResult,
    expected_mistakes: int,
) -> None:
    groups = {
        group.color_level: card_ids_of(group)
        for group in puzzle_with_groups.groups.all()
    }
    cards = (
        groups[1][:3] + groups[2][:1]
        if result == GuessResult.ONE_AWAY
        else groups[1][:2] + groups[2][:2]
    )

    outcome = submit_guess(player, puzzle_with_groups.id, cards, today=today)

    assert outcome.result == result
    assert outcome.state.game.mistakes == expected_mistakes
    assert outcome.state.game.solved_groups == []
    assert outcome.state.game.solution is None


@pytest.mark.django_db
def test_duplicate_guess_in_any_order_costs_nothing(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    group_one = card_ids_of(puzzle_with_groups.groups.get(color_level=1))
    group_two = card_ids_of(puzzle_with_groups.groups.get(color_level=2))
    cards = group_one[:3] + group_two[:1]
    submit_guess(player, puzzle_with_groups.id, cards, today=today)

    with pytest.raises(DuplicateGuess):
        submit_guess(player, puzzle_with_groups.id, list(reversed(cards)), today=today)

    assert Guess.objects.filter(game__player=player).count() == 1
    assert Game.objects.get(player=player, puzzle=puzzle_with_groups).mistakes == 1


@pytest.mark.django_db
def test_invalid_and_solved_card_guesses_are_rejected(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    cards = card_ids_of(puzzle_with_groups.groups.get(color_level=1))
    submit_guess(player, puzzle_with_groups.id, cards, today=today)

    with pytest.raises(InvalidGuess):
        submit_guess(player, puzzle_with_groups.id, cards, today=today)
    with pytest.raises(InvalidGuess):
        submit_guess(player, puzzle_with_groups.id, [1, 2, 3, 999], today=today)

    assert Guess.objects.filter(game__player=player).count() == 1


@pytest.mark.django_db
def test_fourth_mistake_loses_game_and_reveals_solution(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    for cards in distinct_wrong_guesses(puzzle_with_groups, 4):
        outcome = submit_guess(player, puzzle_with_groups.id, cards, today=today)

    assert outcome.result == GuessResult.INCORRECT
    assert outcome.state.game.status == GameStatus.LOST
    assert outcome.state.game.mistakes == 4
    assert isinstance(
        Game.objects.get(player=player, puzzle=puzzle_with_groups).finished_at, datetime
    )
    assert outcome.state.game.solution is not None
    assert len(outcome.state.game.solution) == 4
    assert {group.title for group in outcome.state.game.solution} == {
        "Group 1",
        "Group 2",
        "Group 3",
        "Group 4",
    }

    with pytest.raises(GameOver):
        submit_guess(
            player,
            puzzle_with_groups.id,
            distinct_wrong_guesses(puzzle_with_groups, 1)[0],
            today=today,
        )


@pytest.mark.django_db
def test_fourth_group_wins_game_and_reveals_solution(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    for level in range(1, 4):
        submit_guess(
            player,
            puzzle_with_groups.id,
            card_ids_of(puzzle_with_groups.groups.get(color_level=level)),
            today=today,
        )

    outcome = submit_guess(
        player,
        puzzle_with_groups.id,
        card_ids_of(puzzle_with_groups.groups.get(color_level=4)),
        today=today,
    )

    assert outcome.result == GuessResult.CORRECT
    assert outcome.state.game.status == GameStatus.WON
    assert outcome.state.game.mistakes == 0
    assert isinstance(
        Game.objects.get(player=player, puzzle=puzzle_with_groups).finished_at, datetime
    )
    assert outcome.state.game.solution is not None
    assert len(outcome.state.game.solution) == 4

    with pytest.raises(GameOver):
        submit_guess(
            player,
            puzzle_with_groups.id,
            card_ids_of(puzzle_with_groups.groups.get(color_level=4)),
            today=today,
        )
