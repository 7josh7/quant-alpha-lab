# Lesson

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### What 133 good days prove

The gold pair trade is tuned on 252 days and then earns a Sharpe of about 1.5 on the next 133 days. The standard error of
a yearly Sharpe, its typical error from luck, is roughly the square root of (252 / days). If the trade had no edge at all,
how often would 133 days still show 1.5 or more? The author then tries new thresholds, sees 3.0 on the same 133 days, and
prefers them: what is that 3.0 still evidence of?

- Source: QT ch. 3, Example 3.6 ([record](../qt-03.md))
- Helps with: both

### Break-even cost from two numbers

In the Python version, one-day reversal has a Sharpe of 0.96 before costs and -2.16 after paying 5 bp per trade. Using only
these numbers, what cost would bring it to zero, and what would the Sharpe be at 2 bp? If your broker cannot get you there,
what about the strategy would have to change?

- Source: QT ch. 3, Example 3.7 ([record](../qt-03.md))
- Helps with: both

### What the cut-off test cannot see

The test deletes the last N days, reruns the program and checks that the earlier positions did not move. The gold pair
trade passes it. Yet some of its results still use information a trader would not have had. Where is it, and what other
kinds of look-ahead would pass this test?

- Source: QT ch. 3, Look-Ahead Bias ([record](../qt-03.md))
- Helps with: platform

### Which way missing companies push a result

Your price file holds only companies that survived. Idea A buys stocks that fell a lot. Idea B sells the same stocks
short. Which result looks better than it should, which looks worse, and what does that say about our H3 (reversal) and
H5 (momentum) results?

- Source: QT ch. 3, Example 3.3 ([record](../qt-03.md))
- Helps with: both

## Proposed, not reviewed yet

Nothing yet.
