"""Server clock for determining today's puzzle date."""

from __future__ import annotations

from datetime import date
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone


def today_in_jerusalem() -> date:
    return timezone.now().astimezone(ZoneInfo(settings.TIME_ZONE)).date()
