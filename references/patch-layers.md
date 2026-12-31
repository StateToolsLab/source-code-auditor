# Finding patches that win by coming last

A search gives candidates only. Open the code and find out which one is in effect before you write a finding.

## Leads by language

| Language | How a later one wins | Where to look |
|---|---|---|
| CSS | later rules, specificity, `!important`, `@layer`, load order | the same selector and property twice or more; the number and place of `!important`; inline styles; a cluster of fixes at the end of a file |
| JavaScript / TypeScript | redeclared functions, assignment to `window` or a prototype, repeated listeners | functions with the same name; doubled `addEventListener`; touch-ups after rendering; `setTimeout` used to win; a `MutationObserver` that keeps repairing |
| Python | the last `def` or `class` with a name stays; names replaced after import | duplicate definitions; assignment to a module's attribute; a settings dict updated many times; chains of wrappers, where the order decides the winner; shared tables edited in place; source text replaced and passed to `exec`; `dict.get(key, default)` with an outdated default; a broad `except` |
| PHP | `array_merge`, `+=` and `??` with stacked defaults; order of rewrite rules | definitions inside `function_exists`; errors hidden with `@`; the same check at the entry and in the handler with different answers; settings read before the defaults are added |
| SQL | a later migration undoes an earlier one | columns added and dropped; unused columns; two columns with one meaning; a one-to-one side table added because a column could not be |
| Configuration | several files, environment variables and defaults | for one setting: in how many places can it be decided, and which one is last? |
| Any | feature flags and experiment groups | combinations no setting ever selects; a new group that silently falls back to an old default |

## Writing an override pair (fictional)

- In effect: `.card { padding: 8px !important }` at `style.css:812`
- Not in effect: `style.css:120` (16px) and `style.css:540` (12px)
- If withdrawn: removing 540 changes nothing now; removing 812 gives 12px
- Put together: set line 120 to 8px and drop 540 and 812. Compare the page before and after at the same width

## Looks like an override, but is not

- Rules per screen width, light and dark modes, a theme system
- Frameworks built on inheritance and overriding; replacements made for tests
- A fallback written for old environments, such as the same CSS property twice
- Type-only overloads
- Generated files: look at what generates them

## Do not call these unused without checking

- Names built at run time, files a framework finds by name, handlers that register themselves
- Entry points for outside users; things called only from configuration or a command definition
- Migration history, test fixtures, generated files
- Code reached only from tests: first check whether the real path moved somewhere else

## When two checks overlap

Do not decide by reading alone that one contains the other. If the range is limited, such as characters or a small set
of settings, run both over every value and compare. Only the one with no difference is a candidate for removal.

## With history

- Many small fixes close together around the same lines often mean that nothing was withdrawn
- If a fix came without a test, ask how it was checked
