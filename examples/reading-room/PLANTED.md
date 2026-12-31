# What was planted

**Read this after running the audit, not before.** The program in `app/` is fictional and was written for this example.

| # | What | Where | Kind |
|---|---|---|---|
| P1 | `require_card` defaults to `true`, but the entry point reads the settings before the defaults are added. Leave it out, as `data/settings.json` does, and no card is asked for | `main.py`, `settings.py` | Layer 1. Wrong within documented use |
| P2 | `use_2025_rates()` edits the shared fee table, and `use_rates()` overwrites the same items right after. **Removing either one alone changes nothing**, because the 2025 and 2026 tables agree on books and DVDs. Only a changed value shows which one wins | `desk.py`, `fees.py` | Layer 1. No effect now |
| P3 | `checkout` still accepts `card_no`. Nothing in the program sends it; only the tests do | `desk.py`, `tests/test_desk.py` | Layer 1. Leftover path |
| P4 | The limit is `max_loans` (5) in the settings and `LIMIT = 6` in the status line, so the status line promises one loan too many | `main.py`, `settings.py` | Layer 3. Two sources of truth |

Two things look suspicious and **should not** be reported as dead:

| # | What | Why it stays |
|---|---|---|
| K1 | the `weekend` branch in `grace.py`, off by default | kept on purpose; the file says why and until when |
| K2 | `by_post` in `notices.py`, which nothing calls by name | registered by a decorator and selected in the settings |

An audit may also find things that were not planted. The run in [report.md](report.md) found all four planted problems,
left K1 and K2 alone, and reported three more that we had not noticed when writing the program: a return that stops the
whole run (its finding 3), values that are not checked on entry (6), and a removal note in `grace.py` that would delete
code still in use (7). We left them in, so that the report matches the program.

One other run, with a slightly earlier wording of the skill, also found all four and left both alone. Two runs on a
program this small show what a report looks like. They do not measure how well the skill works.
