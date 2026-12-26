"""Shared fixtures for the game service and API tests."""

from __future__ import annotations

from datetime import date

import pytest

from game.clock import today_in_jerusalem
from game.models import Card, Group, Puzzle
from players.models import Player


@pytest.fixture
def today() -> date:
    return today_in_jerusalem()


@pytest.fixture
def player() -> Player:
    return Player.objects.create()


@pytest.fixture
def puzzle_with_groups(today: date) -> Puzzle:
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    for level in range(1, 5):
        group = Group.objects.create(
            puzzle=puzzle, title=f"Group {level}", color_level=level
        )
        Card.objects.bulk_create(
            [
                Card(puzzle=puzzle, group=group, text=f"W{level}-{index}")
                for index in range(4)
            ]
        )
    return puzzle
