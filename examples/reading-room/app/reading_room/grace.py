"""Weekend grace, kept on purpose.

"weekend" does not count Saturdays and Sundays as late days. It is switched off by default and stays here so that the
2026 fees can be compared with and without it. Remove this file and the `grace` setting after the review in April 2027.
"""
from datetime import timedelta


def days_late(due, returned, grace):
    late = (returned - due).days
    if grace != "weekend":
        return late
    days = (due + timedelta(days=n) for n in range(1, late + 1))
    return sum(day.weekday() < 5 for day in days)
