"""Calendar-month helpers.

The whole system is month-grained (FR-1, FR-3), so months are represented
everywhere as a `date` pinned to the first of the month.
"""

from datetime import date


def month_start(day: date) -> date:
    return day.replace(day=1)


def add_months(month: date, n: int) -> date:
    total = (month.year * 12 + month.month - 1) + n
    return date(total // 12, total % 12 + 1, 1)


def months_between(start: date, end: date) -> int:
    """Whole months from `start` to `end`; negative if `end` precedes `start`."""
    return (end.year - start.year) * 12 + (end.month - start.month)


def month_range(start: date, count: int) -> list[date]:
    return [add_months(start, i) for i in range(count)]


def is_month_start(day: date) -> bool:
    return day.day == 1
