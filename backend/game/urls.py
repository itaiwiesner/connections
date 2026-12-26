from django.urls import path

from .views import GuessCreateView, PuzzleDetailView, TodayPuzzleView

urlpatterns = [
    path("puzzles/today/", TodayPuzzleView.as_view(), name="puzzle-today"),
    path("puzzles/<int:puzzle_id>/", PuzzleDetailView.as_view(), name="puzzle-detail"),
    path(
        "puzzles/<int:puzzle_id>/guesses/",
        GuessCreateView.as_view(),
        name="guess-create",
    ),
]
