from datetime import timedelta

import pytest
from django.http import HttpResponse
from django.test import Client
from django.utils import timezone

from game.domain import GameStatus, GuessResult
from game.models import Game, Guess, Puzzle
from players.models import Player
from players.resolvers import PLAYER_COOKIE, PLAYER_COOKIE_SALT

pytestmark = pytest.mark.django_db


def sign_player_cookie(player_id: str) -> str:
    response = HttpResponse()
    response.set_signed_cookie(PLAYER_COOKIE, player_id, salt=PLAYER_COOKIE_SALT)
    return response.cookies[PLAYER_COOKIE].value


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


def test_puzzle_stats_are_forbidden_until_the_player_finished_the_game() -> None:
    client = Client()
    puzzle = Puzzle.objects.create(
        date=timezone.now().date(), is_published=True, difficulty="easy"
    )
    response = client.get(f"/api/puzzles/{puzzle.id}/stats/")
    assert response.status_code == 403


def test_puzzle_stats_return_player_results() -> None:
    from game.clock import today_in_jerusalem

    today = today_in_jerusalem()
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    player = Player.objects.create()
    create_finished_game(puzzle, player, GameStatus.WON, 4)
    client = Client()
    client.cookies[PLAYER_COOKIE] = sign_player_cookie(str(player.id))

    response = client.get(f"/api/puzzles/{puzzle.id}/stats/")

    assert response.status_code == 200
    body = response.json()
    assert body["puzzle"] == {
        "id": puzzle.id,
        "date": str(puzzle.date),
        "difficulty": "easy",
    }
    assert body["players"] == 1
    assert body["wins"] == 1
    assert body["losses"] == 0
    assert body["win_rate"] == 1.0
    assert body["guess_counts"] == {"4": 1}
    assert body["wins_per_guess_count"] == {"4": 1}


def test_my_stats_return_all_time_player_statistics() -> None:
    from game.clock import today_in_jerusalem

    today = today_in_jerusalem()
    puzzle_a = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    puzzle_b = Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="easy"
    )
    player = Player.objects.create()
    create_finished_game(puzzle_a, player, GameStatus.WON, 4)
    create_finished_game(puzzle_b, player, GameStatus.WON, 5)
    client = Client()
    client.cookies[PLAYER_COOKIE] = sign_player_cookie(str(player.id))

    response = client.get("/api/me/stats/")

    assert response.status_code == 200
    body = response.json()
    assert body["played"] == 2
    assert body["won"] == 2
    assert body["win_rate"] == 1.0
    assert body["current_streak"] == 2
    assert body["best_streak"] == 2
    assert body["wins_per_guess_count"] == {"4": 1, "5": 1}
