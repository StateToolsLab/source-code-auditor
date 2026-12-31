# source-code-auditor

**v0.1.0** · [Introduction page](https://polaris.fivearts.asia/tools/source-code-auditor/en/)

日本語は下にあります / Japanese follows below.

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

---
---

# source-code-auditor（日本語）

**ソースコードの監査役**

**v0.1.0** · [紹介ページ](https://polaris.fivearts.asia/tools/source-code-auditor/)

AI と修正を重ねるうちに残ってしまった、**効いていないコード**を探す Agent Skill です。動いているのに、なぜ動くのか説明できないコードを見つけます。コードを読んで報告するだけで、修正はしません。

> この動きを決めているのは、どの 1 か所でしょうか。それは、コードを読めば分かりますか。

## こんなことはありませんか

「ボタンの文字を大きくして」と AI に頼んでも、変わりませんでした。もう一度頼むと、今度は意図どおり大きくなりました。では、最初の修正指示はどうなったのでしょうか。

最初の修正が取り消されていれば、問題はありません。残っていると、効いた修正と効かなかった修正が混在します。スタイルの指定、設定の合成、関数の包み直しのように、あとから加えた修正が優先される仕組みでは、古い修正が残っていても、見た目や動きには表れません。テストも通ります。次に修正する人や AI は、どれが効いているのかを調べるところから始めることになります。

### コードで見る「後勝ちパッチ」

たとえば、ボタンの文字の大きさを、AI に何度か直してもらったとします。スタイルシート（CSS）には、頼んだ順に指定が積み重なります。

```css
/* もとのサイズ指定:「小さい」→ 不採用 */
.button { font-size: 14px; }

/* 1 回目の修正指示:「まだ小さい」→ 不採用 */
.button { font-size: 16px; }

/* 2 回目の修正指示:「もう少し」→ 不採用 */
.button { font-size: 18px; }

/* 3 回目の修正指示:「これでいい」→ 採用 */
.button { font-size: 20px; }
```

画面に出るのは、採用した 20px だけです。ブラウザーは上から順に読み、同じ指定がまた出てくると、あとのもので上書きするからです。これが「後勝ち」です。

上の 3 つは、壊れているわけではありません。何度も頼んだ修正の跡が、消されずに残っているのです。ただ、このままだと、次に 18px のほうを書き換えても、画面は何も変わりません。実際のコードには、何回目の指示なのかも、なぜ採用しなかったのかも書かれていないことがあります。

これが何度も続くと、「動いているのに、なぜ動くのか説明できない」コードになります。

## 確認する 3 つの観点

| 観点 | 確かめること | 例 |
|---|---|---|
| 1. 後勝ちパッチ（あとから優先される修正） | どの修正がいま効いていて、どれが効いていないか。取り消すと何が変わるか | 上書きされる処理、読み込んだあとで補われる初期値、テストだけが使っている古い処理 |
| 2. 分かりやすさ | 次に読む人が、コードの流れを理解できるか | 少しずつ違うコピー、中身と合わない名前、エラー処理の抜け |
| 3. 全体との整合性 | いま一から書くなら、どの部分が不要になるか | 2 か所に書かれていて内容が食い違うルール、あちこちに散らばった 1 つの機能 |

実験用の切り替えや、互換性を保つための分岐など、意図して残したコードは、理由が書かれていれば問題として数えません。

「外しても何も変わらなかった」というだけでは、効いていないとは判断しません。2 つの処理が、たまたま同じ値を出していることがあるからです。疑わしい処理を明らかに違う値に変え、さらに、効いているはずの処理の値も変えて、こちらでは結果が変わることを確かめます。

## 例

[examples/reading-room](examples/reading-room/) に、こうした問題をわざと仕込んだ、架空の小さなプログラムがあります。仕込んだ問題の一覧と、一覧を見せていない別の AI セッションがこのスキルで監査した報告も、いっしょに置いています（英語）。この監査では、仕込んだ問題を 4 件とも見つけ、意図して残した 2 つの層は問題として扱わず、仕込んでいない問題も 3 件見つけました。自分たちで書いた小さなプログラムなので、報告の内容を紹介するための例であり、監査の性能を評価したものではありません。

同じプログラムを、Codex の 2 つのモデル（GPT-6.1 Sol と GPT-6 Astra）でも 1 回ずつ監査しました。どちらも、仕込んだ 4 件のうち 3 件を見つけ、残りの 1 件（テストだけが使っている古い受け口）は、見たうえで「使われていないとは言い切れない」として指摘から外しました。意図して残した 2 つの層は、どちらも問題として扱いませんでした。

## インストール

このフォルダを、お使いの AI がスキルを読む場所に置きます。Claude Code の場合:

```bash
git clone https://github.com/StateToolsLab/source-code-auditor ~/.claude/skills/source-code-auditor
```

スキル名を指定して依頼します。日本語で頼めば、日本語で返ります。

```
/source-code-auditor src/ を監査して
```

監査では多くのコードを読むため、自動では始まりません。Codex の場合は、作業するフォルダの `.agents/skills/` に置き、`$source-code-auditor` と呼びます。試したのは Claude Code と Codex です。`SKILL.md` の形に対応したほかの AI でも動くかもしれません。

コードを書いたときとは別の、新しいセッションで使ってください。できれば、使う AI のモデルも変えてください。

## 報告の内容

短い報告が返ってきます。中身は、プログラム全体の見取り図、指摘（重大度・場所・根拠つき）、後勝ちパッチの一覧（いま効いているもの → 効いていないもの → 取り消すと何が変わるか）、直す順番、そのままでよい所、疑ったものの問題ではなかった所とその理由です。どう対応するかは、報告を読んだ人が決めます。

見つけても、勝手には直しません。監査役の仕事は、報告するところまでだからです。残してある理由は、作った人にしか分からないことがあります。直すときは、下の Structural Patch Protocol のように、1 つずつ確かめながら進めてください。

## これまでに使ったもの

このスキルの下書きの段階で、同じ作者の 2 つのプログラムに使いました。

- **[Linguarium Board](https://github.com/StateToolsLab/linguarium-board) v0.1.0**（PHP）。AI によるレビューを何度か受けたあとの版です。指摘は 13 件。v0.2.0 で 10 件を直し（一部だけのものを含む）、残りは理由をつけて残しました。2 つの版の違いは公開されています
- **非公開のシミュレーター**（Python）。実験を重ねてきたものです。指摘は 13 件。計算しているのに、結果に影響していない処理がありました。最初の確かめ方は、証拠として不十分でした。効いているはずの処理を外しても、結果が同じだったのです。上に書いた「効いているはずの処理の値も変える」という手順は、この経験から加えました

2 つのプログラムと 1 つの例では、評価とは言えません。見落としや誤りがどれくらいあるか、ふつうにコードレビューを頼むより良いかは、測っていません。

## 限界

- 監査をするのは AI なので、間違いや見落としがあります。指摘をもとに修正する前に、内容を確かめてください
- 「効いていない」と言えるのは、実際に試した設定と入力の範囲だけです。消してよいという意味ではありません
- 変更ごとのコードレビューや、書き方を調べるツール（リンター）、セキュリティ検査の代わりにはなりません
- 小規模から中規模のコードに向いています。大きいときは、フォルダを指定してください

## 関連する取り組み

- [Structural Patch Protocol](https://github.com/StateToolsLab/structural-patch-protocol): 修正を積み重ねずに直すための手順です。1 つ直して確かめ、だめなら取り消してから次に進みます。監査役は、それでも残ってしまったコードを探します
- 公開の前に、コードを整理するほかの公開スキルも読み、文章ではなく観点を参考にしました。[tech-debt-audit](https://github.com/ksimback/tech-debt-skill)、[dead-code-sweep](https://github.com/petekp/agent-skills)、[ai-debt-detector](https://github.com/wshobson/agents)、[fight-repo-rot](https://github.com/subinium/vibesubin) などです。ライブラリの依存関係、型、セキュリティなど、このスキルが扱わない所を見てくれます

## 制作について

StateToolsLab が、AI の助けを借りて作りました。監査の観点は人が決め、文章と例の作成、試用は Claude（Anthropic）と進めました。

## ライセンス

[MIT](LICENSE)
