# Lessons, the project's side: answer the questions in lessons.md first

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Stepping in by hand

When paper trading starts, log every order the program wanted beside every order sent, so that each
override shows up. QT ch. 5 needs the same log for another reason.

- Source: QT ch. 1, Demand on Time ([record](../qt-01.md))
- Helps with: platform

### What a Sharpe of 2 feels like

Show the share of winning months and the longest time under water beside each result (#30).

- Source: QT ch. 2, How Does It Compare with a Benchmark ([record](../qt-02.md))
- Helps with: both

### Old profits

Print the Sharpe by year for every idea (#30), and judge an idea by its recent years first.

- Source: QT ch. 2, How Did the Performance Change over the Years ([record](../qt-02.md))
- Helps with: both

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

### What a month of paper trading can tell you

A paper trading period is passed on matching orders and measured costs, never on its profit. Write that
rule down before starting one.

- Source: QT ch. 5, Testing Your System by Paper Trading ([record](../qt-05.md))
- Helps with: both

### How much money the idea can carry

Show the capital each idea can carry at 1% of volume (#30).

- Source: QT ch. 5, Minimizing Transaction Costs ([record](../qt-05.md))
- Helps with: both

### How sure is a Kelly number?

Size from the low end of the range, once there is something to size.

- Source: QT ch. 6, Example 6.2 ([record](../qt-06.md))
- Helps with: both

### Sizing from the last six months

Do not size from short windows. If a strategy is to shrink after losses, use a slow rule with a cap, and
test it like any other setting.

- Source: QT ch. 6, Optimal Capital Allocation and Leverage ([record](../qt-06.md))
- Helps with: both

### A half-life from nothing

Compare any half-life with what random walks give for the same number of days, and test the pair on days
that were not used to choose it. Build this when a pairs idea is picked, not before.

- Source: QT ch. 7, Example 7.5 ([record](../qt-07.md))
- Helps with: both

### What does the PCA program really trade?

Before trusting a complicated signal, compare its ranking with the simplest rule it might be hiding, such
as the past year's return. HOAIT example 13 uses PCA as well and gets this check first.

- Source: QT ch. 7, Example 7.4 ([record](../qt-07.md))
- Helps with: both

### One trade a year

Before collecting data for an idea, work out how many independent trades it will give. Strategies with a
handful of trades cannot be judged here.

- Source: QT ch. 7, Seasonal Trading Strategies ([record](../qt-07.md))
- Helps with: strategy

### Who is missing from the author's friends

Every idea must name who loses and why they will go on losing. Use it as the first question when ranking.

- Source: QT ch. 8, Can Independent Traders Succeed ([record](../qt-08.md))
- Helps with: both

### Two Googles before 2014

Drop GOOG before 3 April 2014, the first day class C traded. A ticket covers it.

- Source: HOAIT ch. 1, Security Identifiers ([record](../hoait-01.md))
- Helps with: platform

### Every neighbour agrees

Neighbours stay in the gate as one test of four. Passing it is never evidence on its own.

- Source: HOAIT ch. 2, Parameter Sensitivity Testing ([record](../hoait-02.md))
- Helps with: both

### A 42% chance of a great strategy

Always show the deflated Sharpe, which counts the settings tried, and never a PSR alone.

Exercise: beyond the lookback of 5: 300 stocks, the 60-day volatility, the cut at 3, equal slices, daily trading, trading at the next open,
the start date and the 5 bp cost. The cut at 3 could go. The 300 could be replaced by a cost limit: trade every stock whose
spread is below some share of the expected gain.

- Source: HOAIT ch. 2, Parameter Sensitivity Testing ([record](../hoait-02.md))
- Helps with: both

### Predicting tomorrow's price

Models predict returns, never prices. Each result is shown next to the simplest rival, on the same days.

- Source: HOAIT ch. 3, Case Study 1 ([record](../hoait-03.md))
- Helps with: both

### 74% right on pure noise

Split by date, leave a gap as long as the prediction reaches, and run any new model on random prices first.
It must score about 50%.

- Source: HOAIT ch. 4, Splitting of Dataset ([record](../hoait-04.md))
- Helps with: both

### The outlier rule that never fires

Measure outliers against the median, or leave the suspect value out when you compute the spread. Our
own volatility inputs already use only earlier days.

- Source: HOAIT ch. 4, Using Z-score to Identify Outliers ([record](../hoait-04.md))
- Helps with: platform

### Half of the spread is missing

A step that deletes data must report how much it deleted.

- Source: HOAIT ch. 4, Identification of Cointegrated Time Series ([record](../hoait-04.md))
- Helps with: platform

### The regime model that knew

Any fitted label must come from past days only. Our cut-off test catches this mistake, because
smoothed labels move when later days are removed. So run it on every model, not only on trading rules.

- Source: HOAIT ch. 5, Hidden Markov Models; also Markov Switching Dynamic Regression ([record](../hoait-05.md))
- Helps with: both

### The curve it could not continue

"tested out of sample" counts only when every test day comes after every training day.

- Source: HOAIT ch. 5, Support Vector Machines Regression with Wavelet Forecasting ([record](../hoait-05.md))
- Helps with: both

## Proposed, not reviewed yet

Nothing yet.
