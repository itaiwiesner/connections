"""System checks for the game app."""

from __future__ import annotations

from datetime import timedelta

from django.core.checks import CheckMessage
from django.core.checks import Warning as CheckWarning

from .clock import today_in_jerusalem
from .models import Puzzle


def check_upcoming_days_without_puzzle(
    app_configs=None, **kwargs
) -> list[CheckMessage]:
    messages: list[CheckMessage] = []
    today = today_in_jerusalem()
    for offset in range(1, 8):
        day = today + timedelta(days=offset)
        if not Puzzle.objects.filter(date=day).exists():
            messages.append(
                CheckWarning(
                    f"No puzzle for {day.isoformat()}.",
                    hint="Create or publish a puzzle for this date.",
                    id="game.no_upcoming_puzzle",
                )
            )
    return messages
