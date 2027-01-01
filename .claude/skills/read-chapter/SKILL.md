---
name: read-chapter
description: Read one unit of QT or HOAIT into a judged chapter record. Use when a chapter ticket is picked up, or when a record needs rework.
---

# Read a chapter

One unit per run. The record feeds two things: a platform whose backtests can be trusted, and a flow of strategy ideas.
The spec (`gh issue view 1`) holds the bar for each entry type; `records/sample/sample.md` shows the format.

## 1. Know what we have

Read the accepted entries in `records/lists/`, the README, and the parts of `alphalab/` and `tests/` the chapter touches.
Done when you can say, for the chapter's main topics, what the lab already does.

## 2. Read the whole unit

Source: the user's signed-in O'Reilly page. QT is `learning.oreilly.com/library/view/quantitative-trading-2nd/9781119800064/c0N.xhtml`,
HOAIT is `learning.oreilly.com/library/view/hands-on-ai-trading/9781394268436/c00N.xhtml`. The page tool cuts off near
64,000 characters; take the rest section by section, or from the user's own copy if the session has one. If a sign-in or
CAPTCHA appears, stop and tell the user. Include code, tables and figures.

List every outside resource the unit names as you go: in the text, tables, code, notes and references.

Done when every section was read or is named under "Not read", and the resource list is complete.

## 3. Audit the evidence

The pilot's best findings came from distrust. For each result the chapter leans on:

- Recompute the arithmetic.
- Compare text, tables, code and printed output, and the versions in different languages.
- Ask whether the code does what the text says, and whether the test is long enough to carry the conclusion.
- Look up any price jump that seems too good.

Done when each main result is confirmed, contradicted, or marked as something you only suspect.

## 4. Write the record

- Own words, short plain sentences, terms defined at first use. The repo is public.
- A lesson's question must stay unanswered anywhere above "Answers". If a claim would give it away, point to the lesson.
- Try the exercise yourself, without the holdout, and put its result with the answers.
- Leave out what the lab already does. About 12 entries is plenty; an empty type is a good result. Resources are the exception:
  record every one (`AGENTS.md`, "Recording resources"), and they do not count towards the 12.

## 5. Judge it

The user has delegated this. Take a fresh look at each entry as its critic:

| Accept when | Otherwise |
|---|---|
| The source says it, and its numbers were recomputed | Fix it or reject it |
| It would change the platform, a test, or which ideas we try (not asked of a resource) | Reject it |
| A strategy idea has a cause that could still hold today, after costs | Reject it |

Add `Rejected: <reason>` to the text of a rejected entry. Under the title, say who judged the record and when.
Done when no entry is `proposed`.

## 6. Close

`python -m alphalab.records` exits 0 and the full tests pass. Commit, push the working branch, open an issue for each accepted
idea and close the ticket. Ideas are collected here and tested later, after being registered.
