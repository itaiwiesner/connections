"""Sets or renews the signed player cookie on every response."""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest, HttpResponse

from .resolvers import PLAYER_COOKIE, PLAYER_COOKIE_SALT

PLAYER_COOKIE_MAX_AGE = 365 * 24 * 60 * 60


class PlayerCookieMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        player = getattr(request, "player", None)
        if player is not None:
            response.set_signed_cookie(
                PLAYER_COOKIE,
                str(player.id),
                salt=PLAYER_COOKIE_SALT,
                max_age=PLAYER_COOKIE_MAX_AGE,
                httponly=True,
                samesite="Lax",
                secure=settings.SECURE_COOKIES,
                path="/",
            )
        return response
