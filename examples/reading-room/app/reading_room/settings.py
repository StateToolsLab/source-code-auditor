import json
from pathlib import Path

DEFAULTS = {
    "require_card": True,
    "max_loans": 5,
    "loan_days": 14,
    "rates": "2026",
    "grace": "none",
    "notices": ["mail"],
}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def complete(settings):
    return {**DEFAULTS, **settings}
