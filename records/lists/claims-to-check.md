# Claim to check

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### The gold pair trade is free of data snooping

Data snooping means tuning on luck. Two problems, both visible on the page:
- The test cannot carry that conclusion. The lesson "What 133 good days prove" asks you to work out why.
- The text says a position is held until the gap shrinks to 1 standard deviation. The MATLAB and Python code start the
  position columns at zero, not "missing", so the step that carries positions forward has nothing to fill. Python then
  holds only while the gap is beyond 2. MATLAB does the same if its fill function, which is not shown, does what its name
  says. The R code holds correctly. This may explain the different training Sharpes: 2.08, 1.92 and 2.33.

The text also says costs matter little here, but never measures them.

- Source: QT ch. 3, Example 3.6 ([record](../qt-03.md))
- Helps with: strategy
- Proposed check: download GLD and GDX for 2006-2007, run the rule with and without holding the position until its exit, subtract costs and count the round trips in the 133 test days

### Trading at the open rescues one-day reversal

The book says the result turns "very positive" but prints no number. As described, the program uses the opening price to
choose the trade and also trades at that price. It is one change, tried on one year, with no reason given.
The starting point is shaky too. The same strategy and year give a Sharpe before costs of 0.25 in MATLAB, 0.96 in Python
and 0.42 in R. MATLAB sizes positions differently from the other two; I could not explain the gap between Python and R.
All three agree that it loses heavily after costs (-3.19, -2.16, -3.38), and so does our H2.

- Source: QT ch. 3, Example 3.8 ([record](../qt-03.md))
- Helps with: both
- Proposed check: register it first, then run it on dev twice: filled at the same open that gives the signal, and filled at that day's close. If the profit needs the first, it is not real.

### Survivorship turns -42% into +388%

The averages are right for the prices printed. But most of the 388% comes from one stock, NEOF, shown going from 0.875 to
27.9. Its yearly report says it merged ten shares into one in August 2001, so the true gain is about 219%, not 3,089%.
With that fixed, the total is about 101%. The lesson stands, but the size does not.
I also suspect that other prices were adjusted for later splits. URBN's 1.0156 is exactly 8.125 divided by 8, which would
fit three later two-for-one splits; its split dates still need checking. If so, the "lowest-priced" list was picked with
future information.

- Source: QT ch. 3, Example 3.3 ([record](../qt-03.md))
- Helps with: platform
- Proposed check: rebuild both lists from prices as they were in January 2001, with delisted companies

### The worst loss was 10.53%

A drawdown is the fall from the highest point so far. The Excel steps and Figure 3.1 say 10.53%; the MATLAB comment and
the Python output say 9.53%. The second is right: 10.53% is the same fall divided by the low point, not the high.
Worse, the printed Excel and MATLAB formulas take the largest of numbers that are never above zero, so they always
answer 0: no risk at all. Python and R take the smallest, which is correct. So does the lab's `max_drawdown`.

- Source: QT ch. 3, Example 3.5 ([record](../qt-03.md))
- Helps with: platform
- Proposed check: run any drawdown code you copy on returns of +10%, -50%, +20%. The answer must be a 50% loss.

## Proposed, not reviewed yet

Nothing yet.
