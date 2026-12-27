"""Check a parsed calendar for missing dates without inventing celebrations."""
from datetime import date, timedelta


def missing_dates(days, year):
    current = date(year, 1, 1)
    end = date(year + 1, 1, 1)
    missing = []
    while current < end:
        if current.isoformat() not in days:
            missing.append(current.isoformat())
        current += timedelta(days=1)
    return missing
