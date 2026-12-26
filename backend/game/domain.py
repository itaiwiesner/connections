"""Pure game rules and domain vocabulary. No Django imports."""

from __future__ import annotations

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
