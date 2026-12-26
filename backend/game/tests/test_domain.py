import pytest

from game.domain import (
    GROUP_COUNT,
    GROUP_SIZE,
    MAX_MISTAKES,
    DuplicateGuess,
    GameOver,
    GameStatus,
    GuessResult,
    InvalidGuess,
    PuzzleNotFound,
    apply_guess,
    evaluate_guess,
    validate_guess,
)

GROUPS: dict[int, int] = {
    1: 1,
    2: 1,
    3: 1,
    4: 1,
    5: 2,
    6: 2,
    7: 2,
    8: 2,
    9: 3,
    10: 3,
    11: 3,
    12: 3,
    13: 4,
    14: 4,
    15: 4,
    16: 4,
}


def test_validate_guess_returns_sorted_card_ids() -> None:
    assert validate_guess([16, 4, 1, 9], set(GROUPS)) == (1, 4, 9, 16)


@pytest.mark.parametrize(
    "card_ids",
    [
        [1, 2, 3],
        [1, 2, 3, 4, 5],
        [1, 2, 3, 3],
        [1, 2, 3, 99],
        "1234",
        [1, 2, 3, True],
    ],
)
def test_validate_guess_rejects_invalid_cards(card_ids: object) -> None:
    with pytest.raises(InvalidGuess):
        validate_guess(card_ids, set(GROUPS))


def test_validate_guess_rejects_solved_cards() -> None:
    with pytest.raises(InvalidGuess):
        validate_guess([1, 2, 3, 4], set(GROUPS) - {1, 2, 3, 4})


def test_evaluate_guess_detects_correct_group() -> None:
    assert evaluate_guess(GROUPS, [1, 2, 3, 4]) == GuessResult.CORRECT


def test_evaluate_guess_detects_one_away() -> None:
    assert evaluate_guess(GROUPS, [1, 2, 3, 5]) == GuessResult.ONE_AWAY


def test_evaluate_guess_detects_incorrect() -> None:
    assert evaluate_guess(GROUPS, [1, 2, 5, 6]) == GuessResult.INCORRECT


@pytest.mark.parametrize(
    ("result", "mistakes", "solved_count", "expected_mistakes", "expected_status"),
    [
        (GuessResult.CORRECT, 0, 0, 0, GameStatus.PLAYING),
        (GuessResult.ONE_AWAY, 0, 0, 1, GameStatus.PLAYING),
        (GuessResult.INCORRECT, 3, 3, 4, GameStatus.LOST),
        (GuessResult.ONE_AWAY, 2, 3, 3, GameStatus.PLAYING),
        (GuessResult.CORRECT, 3, 3, 3, GameStatus.WON),
    ],
)
def test_apply_guess_updates_mistakes_and_status(
    result: GuessResult,
    mistakes: int,
    solved_count: int,
    expected_mistakes: int,
    expected_status: GameStatus,
) -> None:
    assert apply_guess(result=result, mistakes=mistakes, solved_count=solved_count) == (
        expected_mistakes,
        expected_status,
    )


def test_domain_error_types_are_distinct() -> None:
    assert len({InvalidGuess, DuplicateGuess, GameOver, PuzzleNotFound}) == 4
    assert GROUP_SIZE == 4
    assert GROUP_COUNT == 4
    assert MAX_MISTAKES == 4
