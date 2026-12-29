"""System checks for the game app."""

from __future__ import annotations

from datetime import timedelta

from django.core.checks import CheckMessage
from django.core.checks import Warning as CheckWarning
from django.db import DatabaseError

from .clock import today_in_jerusalem
from .models import Puzzle


def check_upcoming_days_without_puzzle(
    app_configs=None, **kwargs
) -> list[CheckMessage]:
    messages: list[CheckMessage] = []
    today = today_in_jerusalem()
    upcoming = [today + timedelta(days=offset) for offset in range(1, 8)]
    try:
        scheduled = set(
            Puzzle.objects.filter(date__in=upcoming).values_list("date", flat=True)
        )
    except DatabaseError:
        # System checks also run during `migrate` before tables exist.
        return messages
    for day in upcoming:
        if day not in scheduled:
            messages.append(
                CheckWarning(
                    f"No puzzle for {day.isoformat()}.",
                    hint="Create or publish a puzzle for this date.",
                    id="game.no_upcoming_puzzle",
                )
            )
    return messages
