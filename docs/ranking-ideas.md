# How ideas are ranked

Set on 2026-12-23, before any idea was ranked and with HOAIT still unread. If a rule changes later, say so here and rank
every idea again.

## First, four questions

An idea that fails one is not ranked. Say which one it failed.

1. **Who loses?** One sentence names who pays for the profit and why they will keep paying (QT ch. 8).
2. **Can we test it?** The data are on this machine or free, and dated as they were known at the time.
3. **Are there enough bets?** At least 200 separate bets in dev, not counting overlapping positions in the same stock
   twice (QT ch. 7, "One trade a year").
4. **Is there room for costs?** The usual price move over the holding period is at least ten times the cost of a round trip.

## What never counts as evidence

A result printed in HOAIT. Its tests mostly run from 2019 to 2024, with settings chosen on those years, and our sealed
period starts in 2021. An idea from that book is ranked on its cause alone. (Added on 2026-12-23, before any idea was ranked.)

## Then, points

| Question | 0 | 1 | 2 | Weight |
|---|---|---|---|---:|
| How strong is the reason? | A story | Plausible, some evidence | A forced or paid counterparty, shown by others | 2 |
| Which way does our file push it? | Flatters it | Unclear | Hurts it, or little effect | 2 |
| Is its evidence fresh? | Thought of after seeing its own val result | Refines an idea seen on val | No version of it was seen on val | 2 |
| Is it new to us? | Close to one that failed | Shares a part | Different | 1 |
| How simple is it? | A trained model | Three or more settings | At most two settings | 1 |

The highest totals are tested first, three at most. Ties go to the one with fewer settings, then to the one with less work.

## Before testing, and before the holdout

- Each chosen idea is written into `alphalab/registry.py`, with its settings and gates, before any code runs on data. That includes
  a quick look on dev while reading a chapter. If one happens anyway, the record says so and its tries are counted.
- From study 4 on, the luck hurdle counts at least every try in `python -m alphalab.looks`, plus the 14 made before that log
  existed. The log sees only tries that go through our backtester, so use it, and add by hand any that did not. (Added on
  2026-12-23. It changes no idea's points.)
- An idea that passes dev and val is rebuilt by a second builder from the written rule alone, and the daily positions are
  compared (QT ch. 6, "Have a second builder repeat the backtest"). Only then does the user decide about the holdout.
