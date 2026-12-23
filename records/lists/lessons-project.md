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

Drop GOOG before 3 April 2014, the first day class C traded. Done on 2026-12-23. No verdict changed.
Records written before that day quote lab numbers that can differ from the current files in `results/` by a few hundredths.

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

### 61% from random numbers

Every accuracy is printed next to its base rate, and every model is also trained on random inputs.

- Source: HOAIT ch. 6, examples 1-5, Example 2 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### Better than a coin

No accuracy without the base rate of the same days.

Exercise: for the model in Example 2, the base rate of "up" on IVV in dev was 59.3%, and the model reached 59.1%. For the trend model in Example 1, tried on the same fund, it was 54.1% against 50.9%.

- Source: HOAIT ch. 6, examples 1-5, Example 3 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### The regime switch against doing nothing

A timing rule must beat a fixed mix of what it switches between.

- Source: HOAIT ch. 6, examples 1-5, Example 4 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### Do stops help?

A stop is a trading rule like any other. Test it on many stocks, with fills at the open after a gap.

- Source: HOAIT ch. 6, examples 6-10, Example 8 ([record](../hoait-06-ex06-10.md))
- Helps with: both

### Thirty pairs out of 1,395

A search reports how many finds chance would give, and finds count only on later data.

- Source: HOAIT ch. 6, examples 6-10, Example 9 ([record](../hoait-06-ex06-10.md))
- Helps with: both

### Every setting made money

A strategy that only buys is always shown minus an equal mix of the stocks it chose from.

- Source: HOAIT ch. 6, examples 11-15, Example 13; the same remark is made for Examples 11 and 15 ([record](../hoait-06-ex11-15.md))
- Helps with: both

### Saving 65 cents, risking 50 dollars

Measure trading cost from the moment of the decision, so waiting is never free.

- Source: HOAIT ch. 6, examples 11-15, Example 12 ([record](../hoait-06-ex11-15.md))
- Helps with: both

### The answer inside the question

An answer starts at the first price we could trade after the inputs are known. Assert it in code.

- Source: HOAIT ch. 6, examples 11-15, Example 15, published code ([record](../hoait-06-ex11-15.md))
- Helps with: platform

### Bad news gets worse, so buy?

Use plain differences for anything that can be negative, and give each signal a test with a known right answer.

Exercise: with the book's formula, 2 to 4 gives +1 and 4 to 2 gives -0.5, both right. From -4 to -2 it gives -0.5 and from -2 to -4 it gives +1, both wrong. The plain difference gets all four right.

- Source: HOAIT ch. 6, examples 16-19, Example 16, published code ([record](../hoait-06-ex16-19.md))
- Helps with: platform

### 99.9% accurate at what?

Two separate questions for each pattern. Can we find it, and does the price do anything afterwards?
Only the second one pays.

- Source: HOAIT ch. 6, examples 16-19, Example 17 ([record](../hoait-06-ex16-19.md))
- Helps with: both

### A delta that hardly moves

Every formula gets tests at its extremes, where the answer is known without the formula.

- Source: HOAIT ch. 7, Generating Training Data Using Black-Scholes; published code ([record](../hoait-07.md))
- Helps with: platform

### A cost that pays you back

Our costs use the absolute change. A test should show that buying and then selling costs money twice.

- Source: HOAIT ch. 7, Refinement with Real Data; published code ([record](../hoait-07.md))
- Helps with: platform

### Tested on its own homework

A hedge is judged by how little the total moves, up or down, on dates it has never seen.

- Source: HOAIT ch. 7, Results; published code ([record](../hoait-07.md))
- Helps with: both

### From 0.88 to 1.29

Next to every filter, show a filter that skips the same share of days at random.

- Source: HOAIT ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading ([record](../hoait-08.md))
- Helps with: both

### 3.5% a year before costs

Divide the yearly profit by the number of trades first. It is the fastest test there is.

- Source: HOAIT ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading ([record](../hoait-08.md))
- Helps with: both

### Five tables and one winner

The equal mix is always in the table.

- Source: HOAIT ch. 8, Comparison with Conventional Optimization Methods; Model Tactical Asset Allocation Portfolio ([record](../hoait-08.md))
- Helps with: both

### A quarter became a year

A number from a model counts only with the sentence it came from, and a check that the sentence says
it.

- Source: HOAIT ch. 9, Example 1 and Summarization ([record](../hoait-09.md))
- Helps with: both

### It agrees with whoever you say you are

Ask for the strongest case against an idea. I do that for every idea here before I accept it.

- Source: HOAIT ch. 9, Summarization, Prompt 2 ([record](../hoait-09.md))
- Helps with: both

## Proposed, not reviewed yet

Nothing yet.
