import math
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from itertools import permutations


def normalize(value):
    """Make equal answers compare equal whatever type they came back as."""

    if value is None or isinstance(value, bool):
        return value

    if isinstance(value, (int, float, Decimal)):
        return round(Decimal(str(value)), 2)

    if isinstance(value, datetime):
        value = value.date()

    if isinstance(value, date):
        return value.isoformat()

    text = str(value).strip()

    try:
        number = Decimal(text)
        if number.is_finite():
            return round(number, 2)
    except InvalidOperation:
        pass

    try:
        return datetime.fromisoformat(text).date().isoformat()
    except ValueError:
        return text


def rows_match(
    expected: list[dict],
    actual: list[dict],
    ordered: bool = False
) -> bool:
    """Compare results by value.

    Column names and column order are ignored and extra columns are allowed,
    because a question rarely dictates them. Rows must match exactly.
    """

    if len(expected) != len(actual):
        return False

    if not expected:
        return True

    want = [
        tuple(normalize(v) for v in row.values())
        for row in expected
    ]
    got = [
        tuple(normalize(v) for v in row.values())
        for row in actual
    ]

    def arrange(rows):
        return rows if ordered else sorted(rows, key=repr)

    want = arrange(want)

    return any(
        arrange([tuple(row[i] for i in columns) for row in got]) == want
        for columns in permutations(range(len(got[0])), len(want[0]))
    )


def percentile(values: list[float], percent: float) -> float:
    """Nearest-rank percentile, so the result is a real measurement."""

    ranked = sorted(values)

    return ranked[max(0, math.ceil(len(ranked) * percent / 100) - 1)]
