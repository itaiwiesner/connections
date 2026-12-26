"""Parse and validate uploaded puzzle files."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from django.db import transaction

from .clock import today_in_jerusalem
from .domain import GROUP_COUNT, GROUP_SIZE, Difficulty
from .models import Card, Group, Puzzle
from .validation import (
    PuzzleValidationError,
    validate_publish_date,
    validate_published_puzzle,
)


class UploadValidationError(Exception):
    """Raised when an upload is invalid; errors map puzzle index to field."""

    def __init__(self, errors: dict[str, dict[str, list[str]]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


class _EntryError(Exception):
    def __init__(self, errors: dict[str, list[str]]) -> None:
        self.errors = errors


@dataclass(frozen=True)
class UploadGroup:
    level: int
    title: str
    words: list[str]


@dataclass(frozen=True)
class UploadPuzzle:
    date: date | None
    difficulty: str | None
    groups: list[UploadGroup]


def parse_upload(data: object) -> list[UploadPuzzle]:
    if not isinstance(data, list):
        raise UploadValidationError(
            {"": {"": ["The upload must be a JSON array of puzzles."]}}
        )
    puzzles: list[UploadPuzzle] = []
    errors: dict[str, dict[str, list[str]]] = {}
    for index, entry in enumerate(data):
        try:
            puzzles.append(_parse_entry(entry))
        except _EntryError as error:
            errors[str(index)] = error.errors
    if errors:
        raise UploadValidationError(errors)
    return puzzles


def save_upload(data: object) -> None:
    puzzles = parse_upload(data)
    with transaction.atomic():
        for index, puzzle in enumerate(puzzles):
            if puzzle.date is not None:
                try:
                    validate_publish_date(puzzle.date, today=today_in_jerusalem())
                except PuzzleValidationError as error:
                    raise UploadValidationError({str(index): error.errors}) from None
            _save_puzzle(puzzle)


def _parse_entry(entry: object) -> UploadPuzzle:
    if not isinstance(entry, dict):
        raise _EntryError({"": ["Each puzzle must be an object."]})
    errors: dict[str, list[str]] = {}
    puzzle_date = _parse_date_opt(entry.get("date"), errors)
    difficulty = entry.get("difficulty")
    if puzzle_date is not None and difficulty not in {
        item.value for item in Difficulty
    }:
        errors.setdefault("difficulty", []).append("Choose a difficulty.")
    groups, group_errors = _parse_groups(entry.get("groups"))
    if group_errors:
        errors.setdefault("groups", []).extend(group_errors)
    if errors:
        raise _EntryError(errors)
    words = [word for group in groups for word in group.words]
    if len(set(words)) != len(words):
        raise _EntryError({"words": ["Words must be unique within a puzzle."]})
    return UploadPuzzle(date=puzzle_date, difficulty=difficulty, groups=groups)


def _parse_date_opt(raw: object, errors: dict[str, list[str]]) -> date | None:
    if raw is None:
        return None
    if not isinstance(raw, str):
        errors.setdefault("date", []).append("Enter a valid date (YYYY-MM-DD).")
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        errors.setdefault("date", []).append("Enter a valid date (YYYY-MM-DD).")
        return None


def _parse_groups(raw: object) -> tuple[list[UploadGroup], list[str]]:
    if not isinstance(raw, list) or len(raw) != GROUP_COUNT:
        return [], [f"Needs exactly {GROUP_COUNT} groups."]
    groups: list[UploadGroup] = []
    errors: list[str] = []
    for group in raw:
        if not isinstance(group, dict):
            errors.append("Each group must be an object.")
            continue
        level = group.get("level")
        title = group.get("title")
        words = group.get("words")
        if (
            not isinstance(level, int)
            or isinstance(level, bool)
            or not 1 <= level <= GROUP_COUNT
        ):
            errors.append(f"Group level must be between 1 and {GROUP_COUNT}.")
            continue
        if not isinstance(title, str) or not title.strip():
            errors.append("Each group needs a title.")
            continue
        if not isinstance(words, list) or len(words) != GROUP_SIZE:
            errors.append(f"Each group needs exactly {GROUP_SIZE} words.")
            continue
        if any(not isinstance(word, str) or not word.strip() for word in words):
            errors.append("Words cannot be blank.")
            continue
        groups.append(UploadGroup(level=level, title=title.strip(), words=list(words)))
    return groups, errors


def _save_puzzle(puzzle: UploadPuzzle) -> None:
    is_published = puzzle.date is not None
    instance = Puzzle.objects.create(
        date=puzzle.date,
        is_published=is_published,
        difficulty=puzzle.difficulty or "",
    )
    for group in puzzle.groups:
        instance_group = Group.objects.create(
            puzzle=instance, title=group.title, color_level=group.level
        )
        Card.objects.bulk_create(
            [
                Card(puzzle=instance, group=instance_group, text=word)
                for word in group.words
            ]
        )
    if is_published:
        validate_published_puzzle(instance)
