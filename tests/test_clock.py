"""Offline tests for the rule-based NYSE regular-session calendar."""

from datetime import date, datetime

import pytest

from handbook_ibkr import clock
from handbook_ibkr.clock import ET


def test_2026_holidays_and_early_closes():
    assert sorted(clock.holidays_for(2026)) == [
        date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 4, 3), date(2026, 5, 25),
        date(2026, 6, 19), date(2026, 7, 3), date(2026, 9, 7), date(2026, 11, 26), date(2026, 12, 25),
    ]
    assert sorted(clock.early_closes_for(2026)) == [date(2026, 11, 27), date(2026, 12, 24)]


def test_2027_observed_holidays():
    holidays = clock.holidays_for(2027)
    assert date(2027, 6, 18) in holidays  # Juneteenth on a Saturday is observed Friday
    assert date(2027, 7, 5) in holidays  # July 4 on a Sunday is observed Monday
    assert date(2027, 12, 24) in holidays  # Christmas on a Saturday is observed Friday
    assert date(2027, 12, 24) not in clock.early_closes_for(2027)


def test_known_2023_and_2024_early_closes():
    assert date(2023, 7, 3) in clock.early_closes_for(2023)
    assert date(2023, 12, 24) not in clock.early_closes_for(2023)  # a Sunday
    assert {date(2024, 7, 3), date(2024, 11, 29), date(2024, 12, 24)} <= clock.early_closes_for(2024)


def test_saturday_new_year_is_not_observed_on_friday():
    assert date(2027, 12, 31) not in clock.holidays_for(2027)  # Jan 1, 2028 is a Saturday


def test_year_range_is_enforced():
    with pytest.raises(ValueError):
        clock.holidays_for(2100)


def test_session_times_are_eastern():
    s = clock.session_for(date(2026, 12, 10))
    assert (s.open.hour, s.open.minute, s.close.hour) == (9, 30, 16)
    assert s.open.tzinfo is not None and not s.is_early_close
    assert clock.session_for(date(2026, 12, 24)).is_early_close
    assert clock.session_for(date(2026, 12, 12)) is None  # Saturday


def test_naive_datetime_is_rejected():
    with pytest.raises(ValueError):
        clock.to_et(datetime(2026, 12, 10, 12, 0))


def test_new_position_cutoff_regular_and_early_close():
    ok, _ = clock.can_open_new_position(datetime(2026, 12, 10, 15, 44, tzinfo=ET))
    late, why = clock.can_open_new_position(datetime(2026, 12, 10, 15, 45, tzinfo=ET))
    assert ok and not late and "15:45" in why
    assert clock.can_open_new_position(datetime(2026, 12, 24, 12, 44, tzinfo=ET))[0]
    assert not clock.can_open_new_position(datetime(2026, 12, 24, 12, 45, tzinfo=ET))[0]
    assert not clock.can_open_new_position(datetime(2026, 12, 25, 11, 0, tzinfo=ET))[0]
    assert not clock.can_open_new_position(datetime(2026, 12, 10, 9, 0, tzinfo=ET))[0]


def test_minutes_to_close_and_next_trading_day():
    assert clock.minutes_to_close(datetime(2026, 12, 10, 15, 40, tzinfo=ET)) == 20
    assert clock.minutes_to_close(datetime(2026, 12, 12, 10, 0, tzinfo=ET)) is None
    assert clock.next_trading_day(date(2026, 12, 24)) == date(2026, 12, 28)
