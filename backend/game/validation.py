"""Validation shared by the admin form, puzzle upload and seed command."""

from __future__ import annotations

from datetime import date, timedelta

from .domain import GROUP_COUNT, GROUP_SIZE, Difficulty
from .models import Puzzle


class PuzzleValidationError(Exception):
    def __init__(self, errors: dict[str, list[str]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


def validate_publish_date(
    value: date, *, today: date, exclude_puzzle_id: int | None = None
) -> None:
    if value < today + timedelta(days=1):
        raise PuzzleValidationError(
            {"date": ["Published puzzles must be dated tomorrow or later."]}
        )
    taken = Puzzle.objects.filter(date=value)
    if exclude_puzzle_id is not None:
        taken = taken.exclude(pk=exclude_puzzle_id)
    if taken.exists():
        raise PuzzleValidationError({"date": ["This date is already taken."]})


def validate_published_puzzle(puzzle: Puzzle) -> None:
    errors: dict[str, list[str]] = {}

    if puzzle.date is None:
        errors["date"] = ["Required for a published puzzle."]
    if puzzle.difficulty not in {item.value for item in Difficulty}:
        errors["difficulty"] = ["Choose a difficulty."]

    groups = list(puzzle.groups.prefetch_related("cards").all())
    if len(groups) != GROUP_COUNT:
        errors["groups"] = [f"A published puzzle needs {GROUP_COUNT} groups."]

    texts: list[str] = []
    for group in groups:
        field = f"groups[{group.color_level}]"
        if not 1 <= group.color_level <= GROUP_COUNT:
            errors[f"{field}.color_level"] = [f"Must be between 1 and {GROUP_COUNT}."]
        if not group.title.strip():
            errors[f"{field}.title"] = ["Required."]
        cards = list(group.cards.all())
        if len(cards) != GROUP_SIZE:
            errors[f"{field}.words"] = [f"Needs exactly {GROUP_SIZE} words."]
        for card in cards:
            if not card.text.strip():
                errors[f"{field}.words"] = ["Words cannot be blank."]
            texts.append(card.text.strip().upper())

    if len(set(texts)) != len(texts):
        errors["words"] = ["Words must be unique within a puzzle."]
    if errors:
        raise PuzzleValidationError(errors)
