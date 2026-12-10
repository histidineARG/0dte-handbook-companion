"""Market clock in America/New_York, with no third-party calendar dependency.

Every time comparison in the chapter code goes through here, so the machine's own time zone
never matters. The NYSE regular-session calendar is computed from the published holiday rules
(see ``holidays_for``). It is an *educational approximation*: it does not know about ad-hoc
closures (for example a national day of mourning), and it covers years 2023-2035 only. Always
check the exchange calendar before relying on a date; Cboe index options follow the same
regular-session holiday schedule.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
REGULAR_OPEN = time(9, 30)
REGULAR_CLOSE = time(16, 0)
EARLY_CLOSE = time(13, 0)
FIRST_YEAR, LAST_YEAR = 2023, 2035


def now_et() -> datetime:
    return datetime.now(tz=ET)


def to_et(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        raise ValueError("naive datetime: attach a time zone before converting")
    return ts.astimezone(ET)


def parse_hhmm(value: str) -> time:
    hh, mm = value.split(":")
    return time(int(hh), int(mm))


# --- calendar rules -----------------------------------------------------------------------------


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """n-th ``weekday`` (Mon=0) of the month; n=-1 means the last one."""
    if n > 0:
        first = date(year, month, 1)
        return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    last = nxt - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _easter(year: int) -> date:
    """Western Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _observed(day: date) -> date | None:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


@lru_cache(maxsize=32)
def holidays_for(year: int) -> frozenset[date]:
    """Full-day NYSE closures falling in ``year``."""
    if not FIRST_YEAR <= year <= LAST_YEAR:
        raise ValueError(f"calendar rules are only provided for {FIRST_YEAR}-{LAST_YEAR}")
    days = {
        _nth_weekday(year, 1, 0, 3),  # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),  # Presidents Day
        _easter(year) - timedelta(days=2),  # Good Friday
        _nth_weekday(year, 5, 0, -1),  # Memorial Day
        _nth_weekday(year, 9, 0, 1),  # Labor Day
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
    }
    for month, dom in ((6, 19), (7, 4), (12, 25)):  # Juneteenth, Independence Day, Christmas
        days.add(_observed(date(year, month, dom)))
    new_year = date(year, 1, 1)
    if new_year.weekday() != 5:  # a Saturday Jan 1 is NOT observed on the previous Friday
        days.add(_observed(new_year))
    # A Sunday Jan 1 is observed Monday Jan 2; a Saturday Jan 1 produces no closure at all.
    return frozenset(d for d in days if d.year == year)


@lru_cache(maxsize=32)
def early_closes_for(year: int) -> frozenset[date]:
    """13:00 ET early closes: day after Thanksgiving, Dec 24 and Jul 3 (weekday rules)."""
    holidays = holidays_for(year)
    out = {_nth_weekday(year, 11, 3, 4) + timedelta(days=1)}
    dec24, jul3 = date(year, 12, 24), date(year, 7, 3)
    if dec24.weekday() < 5 and dec24 not in holidays:
        out.add(dec24)
    # July 3 is a short day only when July 4 is a weekday after it (Tue-Fri), so July 3 is Mon-Thu.
    if jul3.weekday() < 4 and jul3 not in holidays and date(year, 7, 4).weekday() < 5:
        out.add(jul3)
    return frozenset(d for d in out if d not in holidays)


@dataclass(frozen=True)
class Session:
    day: date
    open: datetime
    close: datetime

    @property
    def is_early_close(self) -> bool:
        return self.close.timetz().replace(tzinfo=None) < REGULAR_CLOSE


def session_for(day: date) -> Session | None:
    """Regular session for ``day`` or None if the market is closed."""
    if day.weekday() >= 5 or day in holidays_for(day.year):
        return None
    close = EARLY_CLOSE if day in early_closes_for(day.year) else REGULAR_CLOSE
    return Session(day, datetime.combine(day, REGULAR_OPEN, tzinfo=ET),
                   datetime.combine(day, close, tzinfo=ET))


def is_trading_day(day: date) -> bool:
    return session_for(day) is not None


def expiry_today(ts: datetime | None = None) -> str:
    """Today's date in ET as IB's lastTradeDateOrContractMonth string (YYYYMMDD)."""
    ts = to_et(ts) if ts else now_et()
    return ts.strftime("%Y%m%d")


def new_position_cutoff(
    session: Session, regular_cutoff: str = "15:45", early_close_minutes: int = 15
) -> datetime:
    """Latest time a NEW position may be opened (illustrative).

    Regular days: the configured ET cutoff (default 15:45). Early-close days:
    close minus ``early_close_minutes``.
    """
    if session.is_early_close:
        return session.close - timedelta(minutes=early_close_minutes)
    return datetime.combine(session.day, parse_hhmm(regular_cutoff), tzinfo=ET)


def can_open_new_position(
    ts: datetime | None = None,
    regular_cutoff: str = "15:45",
    early_close_minutes: int = 15,
) -> tuple[bool, str]:
    """(allowed, reason). Market must be open and before the cutoff."""
    ts = to_et(ts) if ts else now_et()
    session = session_for(ts.date())
    if session is None:
        return False, f"{ts.date()} is not a trading day"
    if ts < session.open:
        return False, "before the open"
    cutoff = new_position_cutoff(session, regular_cutoff, early_close_minutes)
    if ts >= cutoff:
        return False, f"after the new-position cutoff {cutoff.strftime('%H:%M')} ET"
    return True, "ok"


def in_window(ts: datetime, start: str, end: str) -> bool:
    """True when ts (any tz) falls in [start, end) ET on its ET date."""
    t = to_et(ts).timetz().replace(tzinfo=None)
    return parse_hhmm(start) <= t < parse_hhmm(end)


def minutes_to_close(ts: datetime | None = None) -> float | None:
    ts = to_et(ts) if ts else now_et()
    session = session_for(ts.date())
    if session is None:
        return None
    return (session.close - ts).total_seconds() / 60.0


def next_trading_day(day: date) -> date:
    d = day + timedelta(days=1)
    for _ in range(15):
        if is_trading_day(d):
            return d
        d += timedelta(days=1)
    raise LookupError(f"no trading day within 15 days after {day}")
