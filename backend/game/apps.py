from django.apps import AppConfig


class GameConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "game"

    def ready(self) -> None:
        from django.core import checks

        from game import checks as game_checks

        checks.register(game_checks.check_upcoming_days_without_puzzle)
