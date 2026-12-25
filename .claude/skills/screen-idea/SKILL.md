---
name: screen-idea
description: Screen a trading strategy published by someone else, before any backtest. Use when the user brings a strategy from a paper, blog, forum, post or video, or asks to look for new ideas.
---

# Screen an idea

Read the claim as an advertisement: whoever published it chose what to show. A screen uses only what is published and what the
lab already knows. Prices stay closed until the idea is registered (`docs/ranking-ideas.md`).

If the user wants new ideas and named none, take up to five from the sources in `records/lists/resources.md` and screen each.

## 1. Pin down the claim

Go to the original source, usually the paper behind the post. Write down, each with a value or "not stated":

- the rule, precise enough that two people would trade the same positions
- the market, and how long a position is held
- the years tested, and the date it was first made public
- the profit per trade before costs, and the costs charged
- how many versions were tried

Done when every item has an answer. A rule that stays vague is a rejection.

## 2. Look for it in the lab

Search `alphalab/registry.py`, `docs/final-review.md`, all of `records/*.md` (the lists leave out rejected ideas) and the
GitHub issues, open and closed. If the same cause and rule were judged before, report that verdict and stop.

## 3. Doubt the numbers

Results from 2021 on are sealed here too, because they would tell us about our own holdout. Judge on the years through 2020, and
say so if the source mixes them or if you saw later ones.

| Test | Ask | Fails when |
|---|---|---|
| Benchmark | What did simply holding the same market earn over the same years, at the same risk? | Holding did as well |
| Cost | Is the profit per trade above our round trip (one-way costs are in the README)? | It is not |
| Luck | How far is the Sharpe from 0? Its error is about 1 / √years, and the best of N tries looks good for free | Luck explains it |
| Missing companies | Were delisted ones included? Which way does leaving them out push this rule? | They are missing and flatter it |
| Recent years | How did the last years through 2020 do, above all those after it became public? | The profit had gone |
| Niche | Why have large firms not taken it: too small, too slow, too awkward? | Nothing keeps them out |

Drawdown is a question, not a test: ask how deep and how long, measured from the highest point so far. `records/qt-02.md` shows
how large it gets for good strategies.

Done when each test says pass, fail or unknown, with the number or the page behind it. Unknown is a normal answer; name what
would settle it.

## 4. Decide

- **Reject** if any test failed. The first failure is enough, but report all of them.
- **Otherwise** put it through the four questions and the points in `docs/ranking-ideas.md`.

Open one issue per idea, titled `Idea: ...`, with the claim, the table and the source link, in your own words, since the repo is
public. A survivor gets `needs-triage`. A rejected one gets `wontfix` and is closed, so that step 2 finds it next time.

## 5. Ask whether it fits the user

For survivors only. It depends on their hours per week, programming skill, capital, and whether they want monthly income or
long-term growth. Look in your private memory first; ask for what is missing and save the answers there, never in the repo.

Tell the user the verdict first, then the one fact that decided it.
