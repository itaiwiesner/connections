"""DRF serializers: the single source of truth for the API contract."""

from rest_framework import serializers

from .domain import DIFFICULTY_CHOICES, GAME_STATUS_CHOICES, GUESS_RESULT_CHOICES


class ErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()


class CardResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    text = serializers.CharField()


class GroupResponseSerializer(serializers.Serializer):
    color_level = serializers.IntegerField()
    title = serializers.CharField()
    card_ids = serializers.ListField(child=serializers.IntegerField())


class GuessRecordResponseSerializer(serializers.Serializer):
    card_ids = serializers.ListField(child=serializers.IntegerField())
    result = serializers.ChoiceField(choices=GUESS_RESULT_CHOICES)


class GameStateResponseSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=GAME_STATUS_CHOICES)
    mistakes = serializers.IntegerField()
    solved_groups = GroupResponseSerializer(many=True)
    guesses = GuessRecordResponseSerializer(many=True)
    solution = GroupResponseSerializer(many=True, allow_null=True)


class PuzzleStateResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="puzzle.id")
    date = serializers.DateField(source="puzzle.date")
    difficulty = serializers.ChoiceField(
        choices=DIFFICULTY_CHOICES, source="puzzle.difficulty"
    )
    cards = CardResponseSerializer(many=True)
    game = GameStateResponseSerializer()


class GuessRequestSerializer(serializers.Serializer):
    card_ids = serializers.ListField(child=serializers.IntegerField())


class GuessResponseSerializer(serializers.Serializer):
    result = serializers.ChoiceField(choices=GUESS_RESULT_CHOICES)
    puzzle = PuzzleStateResponseSerializer()
