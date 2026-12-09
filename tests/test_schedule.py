"""Schedule tests."""

from datetime import datetime, time

import pytest

from core import is_active

WEEKDAYS = {0, 1, 2, 3, 4}
FROM, UNTIL = time(9, 0), time(18, 0)


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        (datetime(2026, 12, 9, 9, 0), True),  # Wednesday, start included
        (datetime(2026, 12, 9, 17, 59), True),
        (datetime(2026, 12, 9, 18, 0), False),  # end excluded
        (datetime(2026, 12, 9, 8, 59), False),
        (datetime(2026, 12, 12, 10, 0), False),  # Saturday
    ],
)
def test_is_active(now: datetime, expected: bool) -> None:
    assert is_active(now, WEEKDAYS, FROM, UNTIL) is expected
