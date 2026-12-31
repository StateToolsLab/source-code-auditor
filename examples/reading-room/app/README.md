# Reading Room

A small lending desk for a fictional reading room. Standard library only (Python 3.9 or later).

```bash
python3 -m reading_room.main data/settings.json data/requests.json
python3 -m unittest discover -s tests
```

Settings (`data/settings.json`). Anything you leave out takes its default:

| Setting | Default | Meaning |
|---|---|---|
| `require_card` | `true` | refuse a loan unless the card was shown |
| `max_loans` | `5` | items one member may hold |
| `loan_days` | `14` | days until an item is due |
| `rates` | `"2026"` | late-fee table to use |
| `grace` | `"none"` | `"none"`, or `"weekend"` for the comparison described in `grace.py` |
| `notices` | `["mail"]` | how to tell a member about a loan: `mail`, `post` |
