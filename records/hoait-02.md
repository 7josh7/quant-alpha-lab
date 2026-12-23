# HOAIT ch. 2: Foundations of Quantitative Trading

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

The best early chapter: how to go from idea to test without fooling yourself. We already follow most of it.

Terms used below. **Parameter**: a setting you choose, such as a lookback. **PSR**, the probabilistic Sharpe ratio: the chance,
under certain assumptions, that the true Sharpe is above a chosen level.

## Not read

- The figures, which the page tool returns only as captions. Figure 2.4 is a table and was read.

## Entries

### Lesson: Every neighbour agrees
- Source: ch. 2, Parameter Sensitivity Testing
- Helps with: both
- Status: accepted

The chapter says a strategy is likely robust when its results stay similar across many settings. Look at H4's four
settings in `results/study1.txt`, on dev and then on val. What does this test catch, and what does it miss?

### Lesson: A 42% chance of a great strategy
- Source: ch. 2, Parameter Sensitivity Testing
- Helps with: both
- Status: accepted

QuantConnect prints a PSR against a Sharpe of 1. The chapter reads 77% as a 77% chance that the true Sharpe is above 1.
Suppose I test 29 worthless strategies on five years of data and show you only the best. What PSR would you expect to see?

### Claim to check: Use the out-of-sample data two or three times
- Source: ch. 2, Reduce
- Helps with: platform
- Status: rejected
- Proposed check: compare with the lab's rules

Good advice, and looser than ours. We look at val once per idea and at the holdout once ever.

Rejected: the lab already has the stricter rule.

### Strategy idea: Trade two share classes against each other
- Source: ch. 2, Figure 2.4
- Helps with: strategy
- Status: rejected
- Market: pairs such as GOOG and GOOGL
- Data needs: prices within the day
- Costs: 20 bp for a round trip in both stocks at 5 bp each way
- Likely biases: closing prices of two stocks are not taken at the same moment

A gap between two classes of the same company leads to a later return because both own the same business.

Rejected: the gap moves about 10 bp on a typical day, half of the cost. The fast firms that do this trade pay far less than we would.

### Strategy idea: Buy stocks joining the S&P 500
- Source: ch. 2, Figure 2.4
- Helps with: strategy
- Status: rejected
- Market: large US stocks
- Data needs: the dates on which each change was announced and made
- Costs: 5 bp each way
- Likely biases: our file holds today's members, so every addition in it is one that stayed

News that a stock will join the index leads to a higher price because index funds must buy it.

Rejected: it needs dates we do not have, and there are only about 20 to 25 additions a year. As far as I know the effect had mostly
gone by the 2010s; I did not check this.

## Exercise

Take H3. Name every choice in it that could have been different, including those not in its parameter list. Which could be
removed, and which could be replaced by something with a reason?

## Answers

### Every neighbour agrees

It catches a lucky setting. On dev all four H4 settings did well, from 0.98 to 2.82 after costs, so 2.07 was no fluke of one number.
On val they gave 0.12, -0.16, -0.45 and -0.39. The settings all rest on the same cause, so when the cause weakens they
fail together. The test cannot see a changed market, wrong data or a cost that is too low.

For the project: neighbours stay in the gate as one test of four. Passing it is never evidence on its own.

### A 42% chance of a great strategy

About 42%, from strategies that earn nothing. Against a Sharpe of 0 the best one would show about 97%. The PSR handles one
strategy chosen in advance. It does not know how many others were tried. The chapter's reading also treats it as the
chance that the strategy is good, which would need a view on how rare good strategies are.

For the project: always show the deflated Sharpe, which counts the settings tried, and never a PSR alone.

Exercise: beyond the lookback of 5: 300 stocks, the 60-day volatility, the cut at 3, equal slices, daily trading, trading at the next open,
the start date and the 5 bp cost. The cut at 3 could go. The 300 could be replaced by a cost limit: trade every stock whose
spread is below some share of the expected gain.
