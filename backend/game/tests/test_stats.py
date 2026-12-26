from datetime import date

from game.stats import count_by_guess_count, streak, win_rate


def test_win_rate_handles_zero_players() -> None:
    assert win_rate(0, 0) == 0.0


def test_win_rate_computes_wins_over_players() -> None:
    assert win_rate(2, 4) == 0.5


def test_count_by_guess_count_groups_by_guess_count() -> None:
    assert count_by_guess_count([4, 4, 5, 1]) == {1: 1, 4: 2, 5: 1}


def test_streak_counts_runs_of_won_dates() -> None:
    dates = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3), date(2026, 1, 4)]
    assert streak({dates[0], dates[1], dates[3]}, dates) == (1, 2)


def test_streak_resets_on_a_missed_date() -> None:
    dates = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)]
    assert streak({dates[0]}, dates) == (0, 1)
