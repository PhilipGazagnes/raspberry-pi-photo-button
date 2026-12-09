"""
Schedule

Decides whether the service should run at a given time.
Pure function: no clock, no system calls, so it is easy to test.
"""

from collections.abc import Collection
from datetime import datetime, time


def is_active(
    now: datetime,
    weekdays: Collection[int],
    active_from: time,
    active_until: time,
) -> bool:
    """True if `now` falls on an active weekday, in [active_from, active_until).

    Args:
        now: the time to check (local time)
        weekdays: active days, Monday=0 ... Sunday=6
        active_from: start of the active period, included
        active_until: end of the active period, excluded
    """
    return now.weekday() in weekdays and active_from <= now.time() < active_until
