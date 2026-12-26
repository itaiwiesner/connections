import uuid

import pytest
from django.conf import settings
from django.http import HttpResponse
from django.test import RequestFactory
from django.utils.module_loading import import_string

from players.middleware import PLAYER_COOKIE_MAX_AGE, PlayerCookieMiddleware
from players.models import Player
from players.resolvers import PLAYER_COOKIE, PLAYER_COOKIE_SALT
from players.service import get_current_player

request_factory = RequestFactory()


def set_cookie(request, value: str) -> None:
    response = HttpResponse()
    response.set_signed_cookie(PLAYER_COOKIE, value, salt=PLAYER_COOKIE_SALT)
    request.COOKIES[PLAYER_COOKIE] = response.cookies[PLAYER_COOKIE].value


@pytest.mark.django_db
@pytest.mark.parametrize("dotted_path", settings.PLAYER_RESOLVERS)
def test_resolver_contract_creates_and_reuses_a_player(dotted_path: str) -> None:
    resolver = import_string(dotted_path)()
    request = request_factory.get("/")

    first = resolver.resolve(request)

    assert isinstance(first, Player)
    set_cookie(request, str(first.id))
    assert resolver.resolve(request) == first


@pytest.mark.django_db
def test_cookie_resolver_ignores_tampered_cookie() -> None:
    from players.resolvers import CookiePlayerResolver

    request = request_factory.get("/")
    request.COOKIES[PLAYER_COOKIE] = "tampered:value"

    player = CookiePlayerResolver().resolve(request)

    assert player is not None
    assert Player.objects.count() == 1


@pytest.mark.django_db
def test_cookie_resolver_creates_new_player_for_non_uuid_cookie() -> None:
    from players.resolvers import CookiePlayerResolver

    request = request_factory.get("/")
    set_cookie(request, "not-a-uuid")

    player = CookiePlayerResolver().resolve(request)

    assert player is not None
    assert Player.objects.count() == 1


@pytest.mark.django_db
def test_get_current_player_caches_on_request() -> None:
    request = request_factory.get("/")

    first = get_current_player(request)
    second = get_current_player(request)

    assert first == second
    assert Player.objects.count() == 1


@pytest.mark.django_db
def test_middleware_sets_signed_http_only_lax_cookie() -> None:
    player = Player.objects.create()
    request = request_factory.get("/")
    request.player = player
    middleware = PlayerCookieMiddleware(lambda req: HttpResponse())

    response = middleware(request)
    cookie = response.cookies[PLAYER_COOKIE]

    assert cookie["httponly"] is True
    assert cookie["samesite"] == "Lax"
    assert cookie["max-age"] == PLAYER_COOKIE_MAX_AGE
    signed_request = request_factory.get("/")
    signed_request.COOKIES[PLAYER_COOKIE] = cookie.value
    cookie_value = signed_request.get_signed_cookie(
        PLAYER_COOKIE, salt=PLAYER_COOKIE_SALT
    )
    assert uuid.UUID(cookie_value) == player.id
