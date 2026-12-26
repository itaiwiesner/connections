"""Single entry point for obtaining the current player."""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest
from django.utils.module_loading import import_string

from .models import Player
from .resolvers import PlayerResolver


def get_current_player(request: HttpRequest) -> Player:
    player = getattr(request, "player", None)
    if isinstance(player, Player):
        return player

    for dotted_path in settings.PLAYER_RESOLVERS:
        resolver: PlayerResolver = import_string(dotted_path)()
        player = resolver.resolve(request)
        if player is not None:
            request.player = player
            return player

    raise RuntimeError(
        "PLAYER_RESOLVERS must include a resolver that returns a player."
    )
