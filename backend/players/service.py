"""Single entry point for obtaining the current player."""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest
from django.utils.module_loading import import_string

from .models import Player
from .resolvers import PlayerResolver


def get_current_player(request: HttpRequest) -> Player:
    # DRF wraps the request; resolve and cache the player on the underlying
    # HttpRequest so the middleware can set the player cookie.
    http_request = getattr(request, "_request", request)
    player = getattr(http_request, "player", None)
    if isinstance(player, Player):
        return player

    for dotted_path in settings.PLAYER_RESOLVERS:
        resolver: PlayerResolver = import_string(dotted_path)()
        player = resolver.resolve(http_request)
        if player is not None:
            http_request.player = player
            return player

    raise RuntimeError(
        "PLAYER_RESOLVERS must include a resolver that returns a player."
    )
