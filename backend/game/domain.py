"""Pure game rules and domain vocabulary. No Django imports."""

from __future__ import annotations

from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from enum import StrEnum

GROUP_SIZE = 4
GROUP_COUNT = 4
MAX_MISTAKES = 4
MAX_WINNING_GUESSES = GROUP_COUNT + MAX_MISTAKES - 1


class Difficulty(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class GameStatus(StrEnum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class GuessResult(StrEnum):
    CORRECT = "correct"
    ONE_AWAY = "one_away"
    INCORRECT = "incorrect"


DIFFICULTY_CHOICES = [(item.value, item.name.title()) for item in Difficulty]
GAME_STATUS_CHOICES = [(item.value, item.name.title()) for item in GameStatus]
GUESS_RESULT_CHOICES = [
    (item.value, item.name.replace("_", " ").title()) for item in GuessResult
]


class GameError(Exception):
    """Base for expected rule violations mapped to HTTP status codes."""


class InvalidGuess(GameError):
    """The guess does not contain four distinct, unsolved cards from this puzzle."""


class DuplicateGuess(GameError):
    """The same four cards were already guessed."""


class GameOver(GameError):
    """The game is already won or lost."""


class PuzzleNotFound(GameError):
    """The requested puzzle does not exist or is not available."""


class AccessForbidden(GameError):
    """The requester may not see these statistics yet."""


def validate_guess(
    card_ids: object, available_card_ids: Collection[int]
) -> tuple[int, ...]:
    if not isinstance(card_ids, list) or len(card_ids) != GROUP_SIZE:
        raise InvalidGuess(f"A guess needs exactly {GROUP_SIZE} cards.")
    if any(
        not isinstance(card_id, int) or isinstance(card_id, bool)
        for card_id in card_ids
    ):
        raise InvalidGuess("Card ids must be integers.")
    sorted_ids = tuple(sorted(card_ids))
    if len(set(sorted_ids)) != GROUP_SIZE:
        raise InvalidGuess("Cards must be distinct.")
    if not set(sorted_ids).issubset(available_card_ids):
        raise InvalidGuess("Cards must be unsolved cards from this puzzle.")
    return sorted_ids


def evaluate_guess(groups: Mapping[int, int], card_ids: Sequence[int]) -> GuessResult:
    """groups maps each card id to its group's color level."""
    largest_match = max(Counter(groups[card_id] for card_id in card_ids).values())
    if largest_match == GROUP_SIZE:
        return GuessResult.CORRECT
    if largest_match == GROUP_SIZE - 1:
        return GuessResult.ONE_AWAY
    return GuessResult.INCORRECT


def apply_guess(
    *, result: GuessResult, mistakes: int, solved_count: int
) -> tuple[int, GameStatus]:
    new_mistakes = mistakes + (result != GuessResult.CORRECT)
    new_solved_count = solved_count + (result == GuessResult.CORRECT)
    if new_solved_count == GROUP_COUNT:
        return new_mistakes, GameStatus.WON
    if new_mistakes >= MAX_MISTAKES:
        return new_mistakes, GameStatus.LOST
    return new_mistakes, GameStatus.PLAYING
