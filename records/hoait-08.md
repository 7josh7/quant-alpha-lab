# HOAIT ch. 8: AI for Risk Management and Optimization

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Using a model to switch your own strategy on and off, and to choose its settings or the mix of a portfolio.

Terms used below. **Corrective AI**: a second model that predicts whether your strategy will win, and decides whether
to trade. **CPO**: a model that predicts how each setting, or each mix, would do in today's market, and picks the best
one.

## Not read

- The figures.
- What sits behind the authors' paid service. The programs call it but do not show the model or its inputs.

## Entries

### Lesson: From 0.88 to 1.29
- Source: ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading
- Helps with: both
- Status: accepted

Corrective AI lifts a currency strategy's Sharpe from 0.88 to 1.29, over fifteen and a half months of new data.
Suppose the filter knew nothing and skipped days by coin toss. How often would it do at least that well?

### Lesson: 3.5% a year before costs
- Source: ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading
- Helps with: both
- Status: accepted

The strategy sells the euro in the morning and buys it in the afternoon, every day. It earns 3.5% a year before costs,
which the book leaves out on purpose. How many times does it trade in a year, and how much may one trade cost?

### Lesson: Five tables and one winner
- Source: ch. 8, Comparison with Conventional Optimization Methods; Model Tactical Asset Allocation Portfolio
- Helps with: both
- Status: accepted

CPO comes first in four tables. In the fifth, five funds from 2019 to 2022, an equal mix gets 0.62 and CPO 0.42. The
book answers that nobody would have chosen the equal mix, because it did badly before. Do you accept that?

### Claim to check: Corrective AI improves a strategy
- Source: ch. 8, What Is Corrective AI and Conditional Parameter Optimization
- Helps with: strategy
- Status: accepted
- Proposed check: done as study 2 on H3 and H4, with five models trained on shuffled answers beside it

It did not pass in our lab. On val it took H4 from 0.12 to 0.57, but the range of the gain runs from -0.41 to 1.33. One of five
models trained on shuffled answers reached 0.58, and the simple rule "trade only when stocks move very differently from
each other" got 0.83. A small correction to our trading costs alone moved the AI's score from 0.80 to 0.57. Its features are
far fewer than the authors'. So this says our version does not work well enough, not that theirs cannot.

### Claim to check: Choosing settings each day beats fixed settings
- Source: ch. 8, Performance Comparisons (the same example as QT ch. 7)
- Helps with: strategy
- Status: accepted
- Proposed check: on one of our ideas, compare it with a fixed setting, and with a random choice each day

The gold strategy goes from a Sharpe of 1.95 to 2.33 over three years. Trades last minutes and no costs are mentioned.
The features table has 400 rows for each day, which are one day's market seen 400 times. So the model has far fewer
separate examples than it seems. The published live version also uses a date before setting it, so it stops with an
error.

### Strategy idea: Sell each currency during its own working day
- Source: ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading
- Helps with: strategy
- Status: rejected
- Market: euro against dollar
- Data needs: hourly currency prices, which we do not have
- Costs: see the lesson "3.5% a year before costs"
- Likely biases: found in 2012 and tested by people who sell the filter

Companies buying foreign money during their own office hours leads to their currency falling then because dealers need
to be paid for taking the other side.

Rejected: the cause is one of the best in the book, but we have no hourly prices, and it does not survive the lesson "3.5% a year before costs".

### Decide later: Should ideas be combined, and how?
- Source: ch. 8, Conditional Portfolio Optimization
- Helps with: platform
- Status: accepted
- Settled by: having two ideas that pass; until then there is nothing to combine
- Revisit: when a second idea passes dev and val

Start from an equal mix, then one divided by volatility. A model must beat both.

## Exercise

Take any strategy's daily returns. Skip 30% of the days at random, a thousand times, and look at the range of Sharpe
ratios you get.

## Answers

### From 0.88 to 1.29

I simulated it. If the filter skips a tenth of the days, about 5% of the time. If it skips a third or more, about 15%.
The book does not say how many days it skipped. The Sharpe itself is uncertain by about 0.9 either way after so short
a time, so even 1.29 is not clearly above zero.

For the project: next to every filter, show a filter that skips the same share of days at random.

### 3.5% a year before costs

Four trades a day, in and out twice, so about 1,000 a year. That leaves a third of a basis point each before the
profit is gone. At 0.2 basis points a trade the Sharpe falls from 0.88 to about 0.37, at 0.5 it is negative. The
filter also skips days and so saves costs, which would make it look better than it does here.

For the project: divide the yearly profit by the number of trades first. It is the fastest test there is.

### Five tables and one winner

Partly. It is right that you cannot pick the winner afterwards. But an equal mix needs no history to choose it. It is
what you hold when you know nothing, so every method has to beat it. Three of the other tests cover one to two and a
half years, where a Sharpe is uncertain by 0.6 to 1.0. They also come from the people who sell the method. In a
falling market, being allowed to hold cash explains a lot.

For the project: the equal mix is always in the table.
