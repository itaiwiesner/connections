from datetime import timedelta

import pytest
from django.utils import timezone

from game.clock import today_in_jerusalem
from game.domain import AccessForbidden, GameStatus, GuessResult
from game.models import Game, Guess, Puzzle
from game.services import get_my_stats, get_puzzle_stats
from players.models import Player


def create_finished_game(
    puzzle: Puzzle, player: Player, status: GameStatus, guess_count: int
) -> Game:
    game = Game.objects.create(
        player=player,
        puzzle=puzzle,
        status=status,
        finished_at=timezone.now() if status != GameStatus.PLAYING else None,
    )
    for index in range(guess_count):
        Guess.objects.create(
            game=game,
            card_ids=[index * 10 + 1, index * 10 + 2, index * 10 + 3, index * 10 + 4],
            result=GuessResult.INCORRECT,
        )
    return game


@pytest.mark.django_db
def test_get_puzzle_stats_returns_counts_for_finished_games() -> None:
    today = today_in_jerusalem()
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    other = Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="easy"
    )
    player = Player.objects.create()
    create_finished_game(puzzle, player, GameStatus.WON, 4)
    create_finished_game(other, player, GameStatus.LOST, 2)

    stats = get_puzzle_stats(player, puzzle.id, today=today)

    assert stats.players == 1
    assert stats.wins == 1
    assert stats.losses == 0
    assert stats.guess_counts == {4: 1}
    assert stats.wins_per_guess_count == {4: 1}


@pytest.mark.django_db
def test_get_puzzle_stats_rejects_when_player_game_is_not_finished() -> None:
    today = today_in_jerusalem()
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    player = Player.objects.create()

    with pytest.raises(AccessForbidden):
        get_puzzle_stats(player, puzzle.id, today=today)


@pytest.mark.django_db
def test_get_my_stats_reports_played_won_streaks_and_win_distribution() -> None:
    today = today_in_jerusalem()
    puzzle_a = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    puzzle_b = Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="easy"
    )
    puzzle_c = Puzzle.objects.create(
        date=today + timedelta(days=2), is_published=True, difficulty="easy"
    )
    player = Player.objects.create()
    create_finished_game(puzzle_a, player, GameStatus.WON, 4)
    create_finished_game(puzzle_b, player, GameStatus.WON, 5)
    create_finished_game(puzzle_c, player, GameStatus.LOST, 1)

    stats = get_my_stats(player, today=today)

    assert stats.played == 3
    assert stats.won == 2
    assert stats.current_streak == 0
    assert stats.best_streak == 2
    assert stats.wins_per_guess_count == {4: 1, 5: 1}
