# Final review of both books

Written by the agent on 2026-12-23, after reading QT and HOAIT chapter by chapter. The user has not reviewed it.
Ideas are ranked by the rules in [ranking-ideas.md](ranking-ideas.md), which were fixed before any idea was ranked.

## Where we stand

No idea has passed. Nine have been registered and tested, with 37 settings. The data from 2021 on is still unopened.

Two more were tried on dev while reading, without being registered first, which breaks our own rule: "Buy what fell for no shared
reason" with 9 settings, and "Stocks when calm, bonds when wild" with 5. Neither was run on val. If either is ever
registered, those tries count towards its luck hurdle.

## The ranking

Points are 0 to 2 per question. The first three count double, so the most possible is 16.

| Idea | Reason | File's push | Fresh evidence | New to us | Simple | Total | Next step |
|---|---:|---:|---:|---:|---:|---:|---|
| Own the calm stocks, short the wild ones ([record](../records/qt-07.md)) | 2 | 2 | 2 | 2 | 2 | **16** | Tested as study 3: failed |
| Fade only the moves that had no news ([record](../records/qt-03.md)) | 2 | 0 | 1 | 1 | 2 | **9** | Tested in study 4: failed |
| Drift after earnings news ([record](../records/qt-07.md)) | 1 | 1 | 1 | 1 | 2 | **9** | Tested in study 4: failed |
| Buy what fell for no shared reason ([record](../records/hoait-06-ex11-15.md)) | 2 | 0 | 1 | 0 | 1 | **7** | Not in the first three |

**Picked, in this order:**

1. **Own the calm stocks, short the wild ones.** Many investors cannot borrow, which is a lasting reason and one that others have
   documented. Missing failed companies works against it, so a pass would have meant something. No version of it had been seen on
   val, and it needs only two settings.
2. **Fade only the moves that had no news.** Someone in a hurry pays for the rebound, which is a strong reason. But our file
   flatters buying losers, and it repairs H3, whose val result we have seen.
3. **Drift after earnings news.** The reason is weaker, since nobody is forced to trade slowly. Our file could push it either way.
   H6 was a rough version of it and failed.

The fourth, buying what fell for no shared reason, has the same cause as the second, but it is closer to H3 and has three settings.

Left out before the points:

- **Equal risk in every asset class** ([record](../records/hoait-06-ex11-15.md)) fails question 3. Eleven funds held almost all
  the time are far fewer than 200 separate bets. It stays useful as something other fund ideas must beat.
- **H4 with the dispersion rule** fails question 2. It is a repair of a failed idea, chosen after seeing its val result. Dev and
  val can no longer judge it. It also needs real opening prices, which we do not have.

## What study 3 found

Calm stocks did a little better than wild ones, too little to trade. After costs the Sharpe was 0.26 [-0.17, 0.68] in dev and
0.10 [-0.63, 0.84] in val. In val nothing was left once the market's part was taken out. It met 2 of its 6 pass marks.

Our file has no failed companies, which works against this idea, and the ranges are wide. So the study shows no edge we can
use. It does not prove that the effect is absent.

## What study 4 found

Both news ideas failed, and both causes look real. After costs, fading quiet moves made a Sharpe of 0.56 [0.08, 1.03] in dev and
0.19 [-0.55, 0.92] in val. Following earnings-day moves made 0.23 [-0.24, 0.71] and -0.02 [-0.75, 0.72].

News did what the ideas say. In both periods, quiet moves came back more than moves of similar size with news, and moves on
earnings days went on while equally large moves on other days turned around. But in val the profit covers trading costs of
only 6.5 bp and 4.8 bp each way, and we assume 5 bp. The quiet idea also worked only with its 5-day setting, not with 10 or 20.

No setting may be changed now to rescue either idea: we have seen val. What could change the answer is cheaper trading or data
on smaller stocks, where fewer people compete. Smaller stocks also cost more to trade.

## Decisions that were waiting

| Question | Decision |
|---|---|
| Do the book's results spoil our holdout? | Settled: a result printed in HOAIT never counts as evidence. |
| Does a volatility forecast need a model? | Settled: no. Average the last 6, 21 and 63 days until something beats it. |
| Use a language model to read filings? | Settled: no. Filing times and earnings figures exist as tables. |
| Pay for data with delisted companies? | Not now. No idea has earned it. Ask again when one passes dev and val. |
| Use QuantConnect as a second test? | Same moment. It is free, but only the user can open the account. |
| Which paper trading account? Is the data ready in time? | After an idea passes. |
| Add position sizing? Combine ideas? | After one idea passes, and after two. |
| Is the profit only a known factor? | Before any pass is called a success. |

## Where the two books meet

| Topic | Read this one first | The other adds |
|---|---|---|
| A model that switches a strategy on and off | [HOAIT ch. 8](../records/hoait-08.md) | [QT ch. 2](../records/qt-02.md): the short version |
| Choosing settings every day | [HOAIT ch. 8](../records/hoait-08.md) | [QT ch. 7](../records/qt-07.md): the same gold example |
| Pairs of stocks | [QT ch. 7](../records/qt-07.md) | [HOAIT ch. 6](../records/hoait-06-ex06-10.md): how many pairs chance finds |
| Principal components | [QT ch. 7](../records/qt-07.md) | [HOAIT ch. 6](../records/hoait-06-ex11-15.md): a version that only buys |
| Trying many settings | [QT ch. 3](../records/qt-03.md) | [HOAIT ch. 2](../records/hoait-02.md): look at the neighbours |
| Stops | [QT ch. 6](../records/qt-06.md) | [HOAIT ch. 6](../records/hoait-06-ex06-10.md): the test on 406 stocks |

## What to take from the books

- **QT is the better guide to building a test.** Its advice on costs, missing companies and look-ahead held up when we checked it.
- **HOAIT is best read as exercises.** Most of the printed results we could check did not beat a simple rival, or the program did not
  do what the text says. The records name each case.
- The same three questions caught most of it: what does doing nothing earn, what does chance earn, and what does it cost?
