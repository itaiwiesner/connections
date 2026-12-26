"""Persistence for puzzles, groups, cards, games and guesses."""

from __future__ import annotations

from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import Q

from players.models import Player

from .domain import (
    DIFFICULTY_CHOICES,
    GAME_STATUS_CHOICES,
    GROUP_SIZE,
    GUESS_RESULT_CHOICES,
    MAX_MISTAKES,
    GameStatus,
)


class Puzzle(models.Model):
    # NULL date marks a draft; PostgreSQL unique treats NULLs as distinct.
    date = models.DateField(null=True, blank=True, unique=True)
    is_published = models.BooleanField(default=False)
    difficulty = models.CharField(max_length=16, blank=True, choices=DIFFICULTY_CHOICES)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(is_published=False)
                | (Q(date__isnull=False) & ~Q(difficulty="")),
                name="published_puzzle_has_date_and_difficulty",
            )
        ]

    def __str__(self) -> str:
        return str(self.date) if self.date else f"Draft {self.pk}"


class Group(models.Model):
    # Indexed because puzzle lookups load all groups of a puzzle.
    puzzle = models.ForeignKey(
        Puzzle, on_delete=models.CASCADE, related_name="groups", db_index=True
    )
    title = models.CharField(max_length=100)
    color_level = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["color_level"]
        constraints = [
            models.UniqueConstraint(
                fields=["puzzle", "color_level"], name="unique_group_color_per_puzzle"
            ),
            models.CheckConstraint(
                condition=Q(color_level__gte=1) & Q(color_level__lte=4),
                name="group_color_level_in_range",
            ),
        ]

    def __str__(self) -> str:
        return self.title


class Card(models.Model):
    # Denormalized puzzle link lets PostgreSQL enforce card text uniqueness per puzzle.
    puzzle = models.ForeignKey(
        Puzzle, on_delete=models.CASCADE, related_name="cards", db_index=True
    )
    # Indexed because group lookups load all cards of a group.
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name="cards", db_index=True
    )
    text = models.CharField(max_length=100)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["puzzle", "text"], name="unique_card_text_per_puzzle"
            )
        ]

    def __str__(self) -> str:
        return self.text

    def save(self, *args, **kwargs):
        self.puzzle_id = self.group.puzzle_id
        super().save(*args, **kwargs)


class Game(models.Model):
    # Indexed because games are looked up by player and by puzzle statistics.
    player = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="games", db_index=True
    )
    # Indexed because puzzle statistics load all games of a puzzle.
    puzzle = models.ForeignKey(
        Puzzle, on_delete=models.CASCADE, related_name="games", db_index=True
    )
    status = models.CharField(
        max_length=16, choices=GAME_STATUS_CHOICES, default=GameStatus.PLAYING
    )
    mistakes = models.PositiveSmallIntegerField(default=0)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["player", "puzzle"], name="unique_game_per_player_puzzle"
            ),
            models.CheckConstraint(
                condition=Q(mistakes__lte=MAX_MISTAKES),
                name="game_mistakes_within_limit",
            ),
            models.CheckConstraint(
                condition=(
                    Q(status=GameStatus.PLAYING, finished_at__isnull=True)
                    | Q(
                        status__in=[GameStatus.WON, GameStatus.LOST],
                        finished_at__isnull=False,
                    )
                ),
                name="game_finished_at_matches_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.player_id} / {self.puzzle_id} ({self.status})"


class Guess(models.Model):
    # Indexed because game state loads all guesses of a game.
    game = models.ForeignKey(
        Game, on_delete=models.CASCADE, related_name="guesses", db_index=True
    )
    card_ids = ArrayField(models.IntegerField(), size=GROUP_SIZE)
    result = models.CharField(max_length=16, choices=GUESS_RESULT_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["game", "card_ids"], name="unique_guess_cards_per_game"
            )
        ]

    def __str__(self) -> str:
        return f"{self.game_id}: {self.card_ids} ({self.result})"
