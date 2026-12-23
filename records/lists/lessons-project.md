# Lessons, the project's side: answer the questions in lessons.md first

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### What 133 good days prove

Show the number of days and a 90% interval beside every Sharpe. Done in #26: `stats.summary` returns
both, and the study tables and the README show them.

- Source: QT ch. 3, Example 3.6 ([record](../qt-03.md))
- Helps with: both

### What the cut-off test cannot see

Two new tests, both done in #27.
- Cut the data at days 100 and 150 as well. Ours started at day 400, so a signal that uses the average of its first 252
  days passed. I tried one: it passed at 400 and failed at 100 and 150. All six ideas pass at both.
- Multiply one stock's prices by a constant, divide its volume by it, and check that no signal changes. This catches rules
  that use the level of an adjusted price, such as "under 5 dollars": later splits and dividends rewrite that level, so
  nobody saw it at the time. All six ideas pass. `signals.liquid` ranks by adjusted price times volume, so dividends may
  still shift its ranking slightly; I did not measure that.

- Source: QT ch. 3, Look-Ahead Bias ([record](../qt-03.md))
- Helps with: platform

### Which way missing companies push a result

Beside each stock result, say which way missing companies probably push it. Done in #28: an idea cannot be
registered without a direction and a reason.

- Source: QT ch. 3, Example 3.3 ([record](../qt-03.md))
- Helps with: both

## Proposed, not reviewed yet

Nothing yet.
