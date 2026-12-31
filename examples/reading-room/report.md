# Source code audit: Reading Room

> **About this file.** This is the output of one run of the skill (version 0.1.0) with Claude Code, on 31 December 2026. The
> session had not seen [PLANTED.md](PLANTED.md). It is unedited, except for this note and the last line, which named a
> temporary folder. Afterwards we reproduced findings 1 to 7 by hand on a copy, apart from some of the cases listed in 6.

**Target:** `app/`. No git history, so the version is given by file hashes (SHA-256, first 12 digits): `main.py` a2ff80f27dca, `desk.py` 0b1b90248a97, `fees.py` 532dd509675a, `settings.py` 44764d2dc58f, `grace.py` f2033c9eba79, `notices.py` 9bae69853901, `data/settings.json` d4519820de79, `data/requests.json` c758e53608eb. Python, standard library only. Entry points: `python3 -m reading_room.main <settings> <requests>` and the unit tests.

**Looked at:** every file in `app/`.
**Did not look at:** anything outside `app/`, including who else might import it or what real request files contain. Python 3.9, the minimum the README names, was not tried; everything ran on 3.15.0.

**In short:** The overall structure is sound, but three rules are piled up. The card check, the loan limit and the late-fee rates are each decided in more than one place, and for the first two the places disagree today.

**Map:**
- Flow: `main.py` loads the settings and requests, then `run()` creates one `Desk`. `Desk` handles checkout and return, using `notices.py`, `grace.py` and `fees.py`. Loans are held in memory only, and output is printed at the end.
- Setting defaults: `settings.py:4-11`, merged by `complete()`. `Desk` sees the merged settings; the card check in `run()` sees the unmerged ones.
- Loan limit: `max_loans` is enforced at `desk.py:26`. The status message uses a separate constant, `main.py:8`.
- Fee rates: `fees.table()` is meant to be the source. The rates in effect are in the module-wide `RATES`, which is edited in place.
- Lateness: `grace.py`, for both the normal count and the weekend count.

## Findings

| # | Sev | Layer | File:line | What happens | Evidence | Suggested change | Effort |
|---|---|---|---|---|---|---|---|
| 1 | A | 1 | `main.py:18` (merge at `main.py:12`) | **The card check is off when `require_card` is left out of the settings.** The README says the default is `true`, but this line reads the settings before the defaults are added. The shipped `data/settings.json` leaves it out, so the check is off there. No harm shows in the sample, because every sample checkout has `card_shown: true`. | [ran] | Merge once at the top of `run()` and use only the merged settings. Add a test that leaves the setting out. | S |
| 2 | A | 3 | `main.py:8,25`; `desk.py:26` | **The status message uses a fixed limit of 6, while loans are refused at `max_loans` (default 5).** It is wrong whenever `max_loans` is not 6. The shipped sample already shows it: "may borrow 4 more" where 3 is correct. With `max_loans` 8 and 8 items held, it says "-2 more". | [ran] | Remove `LIMIT` and calculate the remainder from `max_loans`, ideally in `Desk` beside the check. | S |
| 3 | A | 2 | `desk.py:34`; `main.py:26,31-34` | **Returning an item that is not on loan stops the whole run.** Only `Refused` is caught, so a `KeyError` ends the program, and no output appears because lines are printed only at the end. It happens after a refused checkout or a second return. The shipped requests with the documented setting `max_loans: 1` trigger it. The shipped sample as it stands does not. | [ran] | Raise `Refused` when the loan is not found. | S |
| 4 | B | 1, 3 | `desk.py:15-16`; `fees.py:3,6-7,10-18` | **Rates are written in three layers, and `use_2025_rates()` has no effect under either rate table.** The `book` and `dvd` values on `fees.py:3` have no effect either. The `magazine` value on that line does count under `"2025"`, because the 2025 table has no magazine rate. `RATES` is also shared, so the last `Desk` created sets the rates for all of them. Today's equal values hide this; it would show once the two tables differ and one process has two desks. `main.py` creates only one. | [ran]; whether 10 yen is the intended 2025 magazine rate [to confirm] | Put `magazine` in the 2025 table, let each `Desk` hold its own table, then withdraw the other layers. | M |
| 5 | B | 2 | `desk.py:21-22`; `main.py:22,24`; `desk.py:34` | **`card_no` works for checkout only.** A return or status request with `card_no` stops with `KeyError: 'member'`. Within `app/`, only the tests use `card_no`; the README and the sample requests do not mention it. | [ran]; intent [to confirm] | Decide whether `card_no` is supported. If so, turn it into a member id in one place for all actions. If not, withdraw it and change the tests to use `member`. | S |
| 6 | B | 2 | `desk.py:30,36`; `main.py:15-25`; `notices.py:22`; `grace.py:11` | **Unknown values are not checked on entry, and each fails differently.** An unknown `kind` is lent, then stops the run on return, even on time. An unknown action is ignored silently. An unknown notice or rate name stops the run. A misspelt `grace` silently means "none". | [ran]; whether such input occurs [to confirm] | Check setting names when settings are loaded, and `kind` and `action` when a request is read. | M |
| 7 | C | 2 | `grace.py:4,10-12` | **The removal note is incomplete.** It says to remove this file after the April 2027 review, but the file also holds the normal late-day count. Deleting it stops the program at import. | [ran] | Move the normal count to `desk.py`, or correct the note. | S |

## Override pairs

**Card check (#1)**
- In effect: `settings.get("require_card")` on the unmerged settings, `main.py:18`.
- Not in effect: `"require_card": True`, `settings.py:5`. Changing it to `False` changed nothing.
- If withdrawn: reading the merged settings instead refuses a checkout without a card. The shipped sample output stays identical.

**Fee rates (#4)**

Each value was changed on its own to a clearly different number.

| Value | Effect under `"2026"` (default) | Effect under `"2025"` |
|---|---|---|
| `fees.py:3` book, dvd | none | none |
| `fees.py:3` magazine | none | **in effect**, unless a 2026 desk was created earlier in the process |
| `fees.py:7` book, dvd (called at `desk.py:15`) | none | none |
| `fees.py:12` 2025 table: book, dvd | none | **in effect** |
| `fees.py:13` 2026 table: book, dvd, magazine | **in effect** | none for a desk on its own |

- Withdrawing the call at `desk.py:15` changed no fee in any combination tried.
- Withdrawing `magazine` from `fees.py:3` gives `KeyError: 'magazine'` under `"2025"`. Add it to the 2025 table first.
- With a 2025 and a 2026 desk in one process, both used the table of the desk created last. A magazine rate from an earlier 2026 desk also stayed in place for the later 2025 desk.

## Order of work

1. **Add a safety net.** Save the output of the sample run. Add tests for: `require_card` left out, the status message, all three kinds under both rate tables, and returning an item not on loan. The current five tests kept passing when the status limit was set to 99, when the card default was turned off, and when the magazine or dvd rates were changed.
2. **Withdraw layers without changing behaviour (#4, then #7).** Add `magazine: 10` to the 2025 table, remove `use_2025_rates()` and its call, stop sharing `RATES`, then drop `fees.py:3`. After each step, the fees for three kinds × two tables × two grace settings should be unchanged.
3. **Then make the fixes that change behaviour, one at a time.** Do #3 before #1: once the card check works, more checkouts are refused, and a later return of a refused item would stop the run. Then do #2, where the sample status line should change from 4 to 3 and nothing else. Decide #5 and #6 with the owner.

## Keep as it is

- `settings.py`: one list of defaults and one merge function. The problem is only where the merge is used.
- `notices.py`: a small register of handlers. `post` looks unused but is selected by the `notices` setting, and it works.
- The loan limit check in `Desk`, and `Refused` as the single way to say no.

## Considered and dropped

- **The weekend grace switch.** It is off by default, but it is documented, tested and has an end date, so it was kept on purpose. It works under both rate tables.
- **`max(0, days_late)` in `fees.py:22`.** It looks redundant with the weekend count, but it is needed: without grace, an early return gives a negative number of days.
- **The `"2025"` and `"2026"` tables give the same fees today.** A selectable old table is a reasonable thing to keep, so this is not a finding in itself.
- **The same item can be lent to two members at once** [ran]. The README does not say whether an item id means one copy or a title, so this is a question for the owner.

## What was run

- **Tests:** all 5 pass on an unchanged copy.
- **Sample run:** exit 0, 7 lines.
- **Fee probe:** checkout 2026-10-01, return 2026-10-20 (5 days late, 3 of them weekdays), for book, dvd and magazine. Settings: default, `"2026"`, `"2025"`, both tables with weekend grace, and two desks in one process in both orders. Unchanged fees were 100 / 250 / 50 yen, or 60 / 150 / 30 with weekend grace. Changing the winning table did change the output, which is the control.
- **Other probes:** the card check with the setting absent, true and false; `max_loans` 1, 2, 5, 6 and 8; and the failure cases in #3, #5 and #6.
- **No random seed** is involved.
- **Limits:** "no effect" holds for these conditions only and is not permission to delete.
- **Files:** the probe script and the edited copies were kept in a temporary folder. `app/` was not changed; its hashes are the same after the runs.
