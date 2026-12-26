"""Thin HTTP layer: parse, call one service, serialize."""

from __future__ import annotations

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from game.clock import today_in_jerusalem
from game.serializers import (
    ErrorResponseSerializer,
    GuessRequestSerializer,
    GuessResponseSerializer,
    PlayerStatsResponseSerializer,
    PuzzleStateResponseSerializer,
    PuzzleStatsResponseSerializer,
)
from game.services import (
    get_my_stats,
    get_puzzle_state,
    get_puzzle_stats,
    get_today_state,
    submit_guess,
)
from players.service import get_current_player


@method_decorator(ensure_csrf_cookie, name="get")
class TodayPuzzleView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="puzzles_today_retrieve",
        summary="Today's puzzle and game state",
        responses={
            200: PuzzleStateResponseSerializer,
            404: ErrorResponseSerializer,
        },
        tags=["game"],
    )
    def get(self, request: Request) -> Response:
        state = get_today_state(get_current_player(request), today=today_in_jerusalem())
        return Response(PuzzleStateResponseSerializer(state).data)


@method_decorator(ensure_csrf_cookie, name="get")
class PuzzleDetailView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="puzzles_retrieve",
        summary="A published past puzzle and game state",
        responses={
            200: PuzzleStateResponseSerializer,
            404: ErrorResponseSerializer,
        },
        tags=["game"],
    )
    def get(self, request: Request, puzzle_id: int) -> Response:
        state = get_puzzle_state(
            get_current_player(request), puzzle_id, today=today_in_jerusalem()
        )
        return Response(PuzzleStateResponseSerializer(state).data)


@method_decorator(csrf_protect, name="post")
class GuessCreateView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="puzzles_guesses_create",
        summary="Submit a guess of four cards",
        request=GuessRequestSerializer,
        responses={
            200: GuessResponseSerializer,
            400: ErrorResponseSerializer,
            404: ErrorResponseSerializer,
            409: ErrorResponseSerializer,
        },
        tags=["game"],
    )
    def post(self, request: Request, puzzle_id: int) -> Response:
        serializer = GuessRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        outcome = submit_guess(
            get_current_player(request),
            puzzle_id,
            serializer.validated_data["card_ids"],
            today=today_in_jerusalem(),
        )
        payload = {"result": outcome.result, "puzzle": outcome.state}
        return Response(GuessResponseSerializer(payload).data)


@method_decorator(ensure_csrf_cookie, name="get")
class PuzzleStatsView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="puzzles_stats_retrieve",
        summary="All players' results for a puzzle",
        responses={
            200: PuzzleStatsResponseSerializer,
            403: ErrorResponseSerializer,
            404: ErrorResponseSerializer,
        },
        tags=["game"],
    )
    def get(self, request: Request, puzzle_id: int) -> Response:
        stats = get_puzzle_stats(
            get_current_player(request), puzzle_id, today=today_in_jerusalem()
        )
        return Response(PuzzleStatsResponseSerializer(stats).data)


@method_decorator(ensure_csrf_cookie, name="get")
class MyStatsView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="me_stats_retrieve",
        summary="The current player's all-time statistics",
        responses={200: PlayerStatsResponseSerializer, 404: ErrorResponseSerializer},
        tags=["game"],
    )
    def get(self, request: Request) -> Response:
        stats = get_my_stats(get_current_player(request), today=today_in_jerusalem())
        return Response(PlayerStatsResponseSerializer(stats).data)
