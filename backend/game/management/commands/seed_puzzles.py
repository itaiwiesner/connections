"""Load original puzzles for today and the preceding week."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from django.core.management.base import BaseCommand
from django.db import transaction

from game.clock import today_in_jerusalem
from game.models import Card, Group, Puzzle
from game.seed_data import SEED_PUZZLES
from game.validation import validate_published_puzzle


class Command(BaseCommand):
    help = "Seed original puzzles for today and the previous seven days."

    def handle(self, *args: Any, **options: Any) -> None:
        today = today_in_jerusalem()
        created = 0
        for offset, data in enumerate(SEED_PUZZLES):
            puzzle_date = today - timedelta(days=offset)
            if Puzzle.objects.filter(date=puzzle_date).exists():
                continue
            self._create_puzzle(data, puzzle_date)
            created += 1
        self.stdout.write(f"Seeded {created} puzzle(s).")

    @transaction.atomic
    def _create_puzzle(self, data: dict[str, Any], puzzle_date: date) -> None:
        puzzle = Puzzle.objects.create(
            date=puzzle_date, is_published=True, difficulty=data["difficulty"]
        )
        for group_data in data["groups"]:
            group = Group.objects.create(
                puzzle=puzzle,
                title=group_data["title"],
                color_level=group_data["level"],
            )
            Card.objects.bulk_create(
                [
                    Card(puzzle=puzzle, group=group, text=word)
                    for word in group_data["words"]
                ]
            )
        validate_published_puzzle(puzzle)
