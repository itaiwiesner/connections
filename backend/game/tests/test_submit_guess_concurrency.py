"""A double submit of the same guess must count once (row lock test)."""

from __future__ import annotations

import threading
from datetime import date

import pytest
from django.db import connection

from game.domain import DuplicateGuess
from game.models import Group, Guess, Puzzle
from game.services import submit_guess
from players.models import Player


def card_ids_of(group: Group) -> list[int]:
    return list(group.cards.order_by("id").values_list("id", flat=True))


@pytest.mark.django_db(transaction=True)
def test_double_submit_cannot_count_twice(
    player: Player, today: date, puzzle_with_groups: Puzzle
) -> None:
    group_one = card_ids_of(puzzle_with_groups.groups.get(color_level=1))
    group_two = card_ids_of(puzzle_with_groups.groups.get(color_level=2))
    cards = group_one[:2] + group_two[:2]
    results: list[str] = []
    barrier = threading.Barrier(2)

    def worker() -> None:
        connection.close()
        barrier.wait()
        try:
            submit_guess(player, puzzle_with_groups.id, cards, today=today)
            results.append("accepted")
        except DuplicateGuess:
            results.append("duplicate")
        finally:
            connection.close()

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(results) == ["accepted", "duplicate"]
    assert Guess.objects.filter(game__player=player).count() == 1
