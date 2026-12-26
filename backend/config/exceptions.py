"""Single mapping from domain and service errors to HTTP responses."""

from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from game.domain import (
    AccessForbidden,
    DuplicateGuess,
    GameOver,
    InvalidGuess,
    PuzzleNotFound,
)

ERROR_STATUS_CODES = {
    InvalidGuess: status.HTTP_400_BAD_REQUEST,
    DuplicateGuess: status.HTTP_409_CONFLICT,
    GameOver: status.HTTP_409_CONFLICT,
    PuzzleNotFound: status.HTTP_404_NOT_FOUND,
    AccessForbidden: status.HTTP_403_FORBIDDEN,
}


def api_exception_handler(exc: Exception, context: dict) -> Response | None:
    response = drf_exception_handler(exc, context)
    if response is not None:
        return response

    for error_type, http_status in ERROR_STATUS_CODES.items():
        if isinstance(exc, error_type):
            return Response({"detail": str(exc)}, status=http_status)
    return None
