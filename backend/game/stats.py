"""Pure statistics rules derived from finished games."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date


def win_rate(wins: int, players: int) -> float:
    if players == 0:
        return 0.0
    return wins / players


def count_by_guess_count(guess_counts: Iterable[int]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for count in guess_counts:
        counts[count] = counts.get(count, 0) + 1
    return counts


def count_wins_per_guess_count(win_guess_counts: Iterable[int]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for count in win_guess_counts:
        counts[count] = counts.get(count, 0) + 1
    return counts


def streak(win_dates: set[date], puzzle_dates: list[date]) -> tuple[int, int]:
    """Return (current, best) streak lengths over the sorted puzzle dates."""
    current = 0
    best = 0
    for puzzle_date in puzzle_dates:
        if puzzle_date in win_dates:
            current += 1
            if current > best:
                best = current
        else:
            current = 0
    return current, best
