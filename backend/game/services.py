"""Use cases: load puzzle state and apply guesses. Owns transactions, not HTTP."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from django.db import transaction
from django.utils import timezone

from players.models import Player

from .domain import (
    DuplicateGuess,
    GameOver,
    GameStatus,
    GuessResult,
    PuzzleNotFound,
    apply_guess,
    evaluate_guess,
    validate_guess,
)
from .models import Card, Game, Group, Guess, Puzzle


@dataclass(frozen=True)
class GroupView:
    color_level: int
    title: str
    card_ids: tuple[int, ...]


@dataclass(frozen=True)
class GameStateView:
    status: GameStatus
    mistakes: int
    solved_groups: list[GroupView]
    guesses: list[Guess]
    solution: list[GroupView] | None


@dataclass(frozen=True)
class PuzzleState:
    puzzle: Puzzle
    cards: list[Card]
    game: GameStateView


@dataclass(frozen=True)
class GuessOutcome:
    result: GuessResult
    state: PuzzleState


def get_today_state(player: Player, *, today: date) -> PuzzleState:
    puzzle = Puzzle.objects.filter(date=today, is_published=True).first()
    if puzzle is None:
        raise PuzzleNotFound("There is no puzzle for today.")
    game, _ = Game.objects.get_or_create(player=player, puzzle=puzzle)
    return _snapshot(puzzle, game, _load_groups(puzzle))


def get_puzzle_state(player: Player, puzzle_id: int, *, today: date) -> PuzzleState:
    puzzle = _available_puzzle(puzzle_id, today=today)
    game, _ = Game.objects.get_or_create(player=player, puzzle=puzzle)
    return _snapshot(puzzle, game, _load_groups(puzzle))


def submit_guess(
    player: Player, puzzle_id: int, card_ids: object, *, today: date
) -> GuessOutcome:
    with transaction.atomic():
        puzzle = _available_puzzle(puzzle_id, today=today)
        game, _ = Game.objects.select_for_update(of=("self",)).get_or_create(
            player=player, puzzle=puzzle
        )
        groups = _load_groups(puzzle)
        state = _snapshot(puzzle, game, groups)
        if state.game.status != GameStatus.PLAYING:
            raise GameOver("This game is already finished.")

        unsolved_card_ids = {
            card.id for group in groups for card in group.cards.all()
        } - {
            card_id
            for solved in state.game.solved_groups
            for card_id in solved.card_ids
        }
        sorted_ids = validate_guess(card_ids, unsolved_card_ids)
        previous_guesses = {tuple(guess.card_ids) for guess in state.game.guesses}
        if sorted_ids in previous_guesses:
            raise DuplicateGuess("You already guessed those cards.")

        groups_by_card = {
            card.id: group.color_level for group in groups for card in group.cards.all()
        }
        result = evaluate_guess(groups_by_card, sorted_ids)
        Guess.objects.create(game=game, card_ids=list(sorted_ids), result=result)

        mistakes, status = apply_guess(
            result=result,
            mistakes=game.mistakes,
            solved_count=len(state.game.solved_groups),
        )
        if status != game.status:
            game.status = status
            game.finished_at = timezone.now()
        game.mistakes = mistakes
        game.save(update_fields=["mistakes", "status", "finished_at"])

        return GuessOutcome(result=result, state=_snapshot(puzzle, game, groups))


def _available_puzzle(puzzle_id: int, *, today: date) -> Puzzle:
    puzzle = Puzzle.objects.filter(
        pk=puzzle_id, is_published=True, date__lte=today
    ).first()
    if puzzle is None:
        raise PuzzleNotFound("Puzzle not found.")
    return puzzle


def _load_groups(puzzle: Puzzle) -> list[Group]:
    return list(puzzle.groups.prefetch_related("cards").all())


def _snapshot(puzzle: Puzzle, game: Game, groups: list[Group]) -> PuzzleState:
    cards = sorted(
        (card for group in groups for card in group.cards.all()),
        key=lambda card: card.id,
    )
    group_views = [
        GroupView(
            color_level=group.color_level,
            title=group.title,
            card_ids=tuple(sorted(card.id for card in group.cards.all())),
        )
        for group in groups
    ]
    guesses = list(game.guesses.all())
    solved_card_ids = {
        card_id
        for guess in guesses
        if guess.result == GuessResult.CORRECT
        for card_id in guess.card_ids
    }
    solved_groups = [
        group for group in group_views if set(group.card_ids) <= solved_card_ids
    ]
    return PuzzleState(
        puzzle=puzzle,
        cards=cards,
        game=GameStateView(
            status=game.status,
            mistakes=game.mistakes,
            solved_groups=solved_groups,
            guesses=guesses,
            solution=group_views if game.status != GameStatus.PLAYING else None,
        ),
    )
