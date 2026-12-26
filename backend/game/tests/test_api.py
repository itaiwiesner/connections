from datetime import timedelta

import pytest
from django.test import Client

from game.clock import today_in_jerusalem
from game.domain import GameStatus, GuessResult
from game.models import Card, Game, Group, Guess, Puzzle
from players.resolvers import PLAYER_COOKIE

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client() -> Client:
    return Client(enforce_csrf_checks=True)


@pytest.fixture
def seeded_today() -> Puzzle:
    today = today_in_jerusalem()
    puzzle = Puzzle.objects.create(date=today, is_published=True, difficulty="easy")
    for level in range(1, 5):
        group = Group.objects.create(
            puzzle=puzzle, title=f"Secret title {level}", color_level=level
        )
        Card.objects.bulk_create(
            [
                Card(puzzle=puzzle, group=group, text=f"SECRET{level}-{i}")
                for i in range(4)
            ]
        )
    return puzzle


def card_ids(
    api_client: Client, puzzle_id: int, *, group_level: int | None = None
) -> list[int]:
    response = api_client.get(f"/api/puzzles/{puzzle_id}/")
    assert response.status_code == 200
    cards = response.json()["cards"]
    if group_level is None:
        return [card["id"] for card in cards]
    return [
        card["id"] for card in cards if card["text"].startswith(f"SECRET{group_level}-")
    ]


def post_guess(api_client: Client, puzzle_id: int, cards: list[int]):
    return api_client.post(
        f"/api/puzzles/{puzzle_id}/guesses/",
        data={"card_ids": cards},
        content_type="application/json",
        HTTP_X_CSRFTOKEN=api_client.cookies["csrftoken"].value,
    )


def test_get_today_returns_cards_and_game_state_without_solution(
    api_client: Client, seeded_today: Puzzle
) -> None:
    puzzle = seeded_today

    response = api_client.get("/api/puzzles/today/")
    body = response.json()

    assert response.status_code == 200
    assert body["id"] == puzzle.id
    assert body["date"] == str(puzzle.date)
    assert body["difficulty"] == "easy"
    assert len(body["cards"]) == 16
    assert set(body["cards"][0]) == {"id", "text"}
    assert body["game"] == {
        "status": "playing",
        "mistakes": 0,
        "solved_groups": [],
        "guesses": [],
        "solution": None,
    }
    assert "Secret title" not in response.content.decode()
    assert PLAYER_COOKIE in response.cookies
    assert "csrftoken" in response.cookies


def test_get_today_returns_404_when_no_puzzle_today(api_client: Client) -> None:
    response = api_client.get("/api/puzzles/today/")
    assert response.status_code == 404


def test_get_puzzle_returns_404_for_draft_future_and_unknown(
    api_client: Client,
) -> None:
    today = today_in_jerusalem()
    draft = Puzzle.objects.create(is_published=False)
    future = Puzzle.objects.create(
        date=today + timedelta(days=1), is_published=True, difficulty="hard"
    )

    assert api_client.get(f"/api/puzzles/{draft.id}/").status_code == 404
    assert api_client.get(f"/api/puzzles/{future.id}/").status_code == 404
    assert api_client.get("/api/puzzles/999999/").status_code == 404


def test_submit_guess_requires_csrf_token(
    api_client: Client, seeded_today: Puzzle
) -> None:
    puzzle = seeded_today
    api_client.get("/api/puzzles/today/")

    response = api_client.post(
        f"/api/puzzles/{puzzle.id}/guesses/",
        data='{"card_ids": [1, 2, 3, 4]}',
        content_type="application/json",
    )

    assert response.status_code == 403
    assert Guess.objects.count() == 0


def test_submit_correct_guess_updates_state(
    api_client: Client, seeded_today: Puzzle
) -> None:
    puzzle = seeded_today
    api_client.get("/api/puzzles/today/")
    ids = card_ids(api_client, puzzle.id, group_level=2)

    response = post_guess(api_client, puzzle.id, ids)
    body = response.json()

    assert response.status_code == 200
    assert body["result"] == GuessResult.CORRECT
    assert body["puzzle"]["game"]["status"] == GameStatus.PLAYING
    assert body["puzzle"]["game"]["mistakes"] == 0
    assert body["puzzle"]["game"]["solved_groups"] == [
        {"color_level": 2, "title": "Secret title 2", "card_ids": sorted(ids)}
    ]
    assert body["puzzle"]["game"]["guesses"] == [
        {"card_ids": sorted(ids), "result": "correct"}
    ]
    assert body["puzzle"]["game"]["solution"] is None
    assert "Secret title 1" not in response.content.decode()
    assert Guess.objects.count() == 1


def test_submit_one_away_and_duplicate_and_invalid(
    api_client: Client, seeded_today: Puzzle
) -> None:
    puzzle = seeded_today
    api_client.get("/api/puzzles/today/")
    first_group = card_ids(api_client, puzzle.id, group_level=1)
    second_group = card_ids(api_client, puzzle.id, group_level=2)
    one_away = first_group[:3] + second_group[:1]

    def post(cards: list[int]) -> int:
        return post_guess(api_client, puzzle.id, cards).status_code

    assert post(one_away) == 200
    games = list(Game.objects.filter(puzzle=puzzle))
    assert len(games) == 1
    assert games[0].mistakes == 1
    assert post(list(reversed(one_away))) == 409
    assert games[0].mistakes == 1
    assert post(first_group[:2]) == 400
    assert post(one_away[:3] + [999]) == 400
    assert Guess.objects.count() == 1


def test_losing_reveals_solution_and_rejects_further_guesses(
    api_client: Client, seeded_today: Puzzle
) -> None:
    puzzle = seeded_today
    api_client.get("/api/puzzles/today/")
    first_group = card_ids(api_client, puzzle.id, group_level=1)
    second_group = card_ids(api_client, puzzle.id, group_level=2)
    wrong_guesses = [
        first_group[:2] + second_group[:2],
        first_group[:2] + second_group[2:],
        first_group[2:] + second_group[:2],
        first_group[2:] + second_group[2:],
    ]

    for cards in wrong_guesses:
        response = post_guess(api_client, puzzle.id, cards)
        assert response.status_code == 200

    body = response.json()
    assert body["result"] == GuessResult.INCORRECT
    assert body["puzzle"]["game"]["status"] == GameStatus.LOST
    assert body["puzzle"]["game"]["mistakes"] == 4
    assert len(body["puzzle"]["game"]["solution"]) == 4
    assert {group["title"] for group in body["puzzle"]["game"]["solution"]} == {
        f"Secret title {level}" for level in range(1, 5)
    }

    assert post_guess(api_client, puzzle.id, wrong_guesses[0]).status_code == 409


def test_cannot_guess_on_unpublished_or_future_puzzle(
    api_client: Client, seeded_today: Puzzle
) -> None:
    _ = seeded_today
    api_client.get("/api/puzzles/today/")
    draft = Puzzle.objects.create(is_published=False)
    future = Puzzle.objects.create(
        date=today_in_jerusalem() + timedelta(days=1),
        is_published=True,
        difficulty="hard",
    )

    for puzzle in (draft, future):
        assert post_guess(api_client, puzzle.id, [1, 2, 3, 4]).status_code == 404
    assert Guess.objects.count() == 0
