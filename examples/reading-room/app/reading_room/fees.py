"""Late fees, in yen per day."""

RATES = {"book": 10, "magazine": 10, "dvd": 30}


def use_2025_rates():
    RATES.update(book=20, dvd=50)


def table(year):
    return {
        "2025": {"book": 20, "dvd": 50},
        "2026": {"book": 20, "dvd": 50, "magazine": 10},
    }[year]


def use_rates(year):
    RATES.update(table(year))


def late_fee(kind, days_late):
    return RATES[kind] * max(0, days_late)
