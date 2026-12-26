"""Player resolution strategies, ordered by settings.PLAYER_RESOLVERS."""

from __future__ import annotations

import uuid
from typing import Protocol

from django.core.signing import BadSignature
from django.http import HttpRequest

from .models import Player

PLAYER_COOKIE = "player_id"
PLAYER_COOKIE_SALT = "connections.player"


class PlayerResolver(Protocol):
    def resolve(self, request: HttpRequest) -> Player | None: ...


class CookiePlayerResolver:
    """Resolves the signed player cookie, creating a player when absent."""

    def resolve(self, request: HttpRequest) -> Player | None:
        try:
            raw_id = request.get_signed_cookie(
                PLAYER_COOKIE, default=None, salt=PLAYER_COOKIE_SALT
            )
        except BadSignature:
            raw_id = None

        if raw_id is not None:
            try:
                player_id = uuid.UUID(str(raw_id))
            except ValueError:
                player_id = None
            if player_id is not None:
                player, _ = Player.objects.get_or_create(id=player_id)
                return player

        return Player.objects.create()
