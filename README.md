# source-code-auditor

**v0.1.0** · [日本語](README.ja.md) · [Introduction page](https://polaris.fivearts.asia/tools/source-code-auditor/en/)

An Agent Skill that reads a codebase and looks for **patches that were never withdrawn**: code that works, although nobody can say which line makes it work. It reads, it reports, and it never edits.

> Which one place decides this behaviour? Can you tell by reading the code?

## The problem

You ask an AI to fix something. It does not work. You ask again, and now it works. What happened to the first fix?

If it was taken out, all is well. If it stayed, the program now holds a fix that works and one that does not. When the last one wins, as in stylesheets, merged settings or wrapped functions, the leftover never shows. The tests pass. The next person, or the next AI session, has to work out which one is in effect before changing anything.

### In code

Say you asked an AI several times to adjust the text size of a button. In the stylesheet, the settings pile up in the order you asked.

```css
/* Original size: "Too small" -> rejected */
.button { font-size: 14px; }

/* First request: "Still small" -> rejected */
.button { font-size: 16px; }

/* Second request: "A bit more" -> rejected */
.button { font-size: 18px; }

/* Third request: "That's it" -> adopted */
.button { font-size: 20px; }
```

Only the 20px you adopted reaches the screen. The browser reads from top to bottom, and when the same setting appears again, the later one overwrites the earlier.

The three above are not broken. They are the traces of requests made one after another, never cleared away. But if someone now edits the 18px, nothing on the screen changes. Real code may not say which request a line came from, or why it was rejected.

After many sessions you get code that works for reasons no one can state.

## What it looks for

| Layer | Question | Examples |
|---|---|---|
| 1. Patches that win by coming last | What is in effect, what is not, and what changes if we withdraw it? | an overridden step, defaults merged after they were read, an old path that only the tests use |
| 2. Clarity | Can the next reader follow it? | copies with small changes, names that no longer fit, missing handling of failure |
| 3. Fit with the whole | If we wrote it today, what would disappear? | one rule in two places with two answers, one feature scattered across files |

Layers kept on purpose, such as experiment switches or compatibility branches, are not counted when the code says why they are there.

For a step that seems to have no effect, the skill does not trust "I removed it and nothing changed". Two steps may happen to give the same value. It changes the suspected step to a clearly different value, and then changes the winning step as a control, to see that the output does move.

## Example

[examples/reading-room](examples/reading-room/) is a small fictional program with such layers planted in it, a list of what was planted, and the report from one run of this skill by a session that had not seen the list. That run found the four planted problems, left the two deliberate layers alone, and reported three problems we had not planted. The program is small and was written by us, so this shows what a report looks like, not how well the skill works.

We also ran it once each on two models in Codex, GPT-6.1 Sol and GPT-6 Astra, on the same program. Both found three of the four planted problems. Both looked at the fourth, an old path that only the tests use, and dropped it because they could not say it was unused. Neither reported the two deliberate layers.

## Install

Copy this folder to where your agent looks for skills. For Claude Code:

```bash
git clone https://github.com/StateToolsLab/source-code-auditor ~/.claude/skills/source-code-auditor
```

Then ask for it by name, in any language:

```
/source-code-auditor src/
```

It does not start on its own, because an audit reads a lot of code. For Codex, put it in `.agents/skills/` of the folder you work in and call it with `$source-code-auditor`. Claude Code and Codex have been tried. Other agents that support the `SKILL.md` format may work too.

Use a fresh session, not the one that wrote the code. If you can, use a different model.

## What you get

A short report: a map of the program, findings with severity, place and evidence, override pairs (in effect → not in effect → what changes if withdrawn), an order of work, the parts to leave alone, and suspicions that were dropped with the reason. You decide what to do with it.

It never fixes what it finds. An auditor's job ends with the report, and only the people who made the code may know why something was kept. When you do fix it, go one change at a time and check each one, as in the Structural Patch Protocol below.

## Use so far

Early drafts of this skill were tried on two programs by the same author.

- **[Linguarium Board](https://github.com/StateToolsLab/linguarium-board) v0.1.0** (PHP), which had already been through several AI reviews. 13 findings. Ten were fixed in v0.2.0, some of them in part, and the rest were left with a reason. The difference between the two versions is public.
- **A private simulator** (Python) built up over many experiments. 13 findings, including steps that were computed and had no effect on the result. The first way of proving this was not good enough: removing the winning step gave the same output too. That is why the control described above is in the skill.

Two programs and one example are not an evaluation. How many problems it misses, how often it is wrong, and whether it beats simply asking for a review have not been measured.

## Limits

- The auditor is an AI. It can be wrong, and it can miss things. Check a finding before acting on it.
- "No effect" holds only for the settings and input that were run. It is not permission to delete.
- It is not a review of a single change, a linter or a security scan.
- Best for small and medium codebases. For a large one, name a folder.

## Related

- [Structural Patch Protocol](https://github.com/StateToolsLab/structural-patch-protocol): how to change code without leaving such layers. Try one change, check it, withdraw it if it fails, then try the next. The auditor finds what is left when that did not happen.
- Before this release we read other public skills for cleaning up code and borrowed viewpoints, not text, from them, among them [tech-debt-audit](https://github.com/ksimback/tech-debt-skill), [dead-code-sweep](https://github.com/petekp/agent-skills), [ai-debt-detector](https://github.com/wshobson/agents) and [fight-repo-rot](https://github.com/subinium/vibesubin). They cover ground this one leaves out, such as dependencies, types and security.

## How this was built

Made by StateToolsLab with AI assistance. The viewpoints were set by a person; the text, the example and the trial runs were made with Claude (Anthropic).

## License

[MIT](LICENSE)
