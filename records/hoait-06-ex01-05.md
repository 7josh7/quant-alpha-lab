# HOAIT ch. 6, examples 1-5: Applied Machine Learning

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Trend scanning on Bitcoin, input preparation, momentum against reversal, calm and wild regimes, and currency
forecasts.

Terms used below. **Regime**: a spell in which the market behaves in one way. **Base rate**: how often you are right
by always giving the most common answer.

## Not read

- The figures, including every results sheet. The Sharpe ratios below come from the notes published with the programs.

## Entries

### Lesson: 61% from random numbers
- Source: ch. 6, Example 2
- Helps with: both
- Status: accepted

The inputs are random numbers, made by the program itself. The model still predicts next week's direction of SPY
correctly 61% of the time, on data it has not seen. What did it learn?

### Lesson: Better than a coin
- Source: ch. 6, Example 3
- Helps with: both
- Status: accepted

The model says each day whether momentum or reversal will win, and is right 52.8% of the time. The book calls that
slightly better than guessing. Over the full history, reversal won on 14,764 of 25,588 days. What is the right thing
to compare with?

### Lesson: The regime switch against doing nothing
- Source: ch. 6, Example 4
- Helps with: both
- Status: accepted

The program holds stocks in calm markets and long bonds in wild ones. I ran it on our funds from June 2011 to 2015,
once a week. Before looking at the answer, write down what you would compare it with. Which rival would worry you
most?

### Claim to check: The wavelet model forecasts currencies
- Source: ch. 6, Example 5
- Helps with: platform
- Status: accepted
- Proposed check: feed the forecaster random price series, then compare it with a forecast of no change

I ran the published forecaster on 150 random series. Its typical error was 2.8 times that of saying "no change". It
expected a move of 1.1% on average where the real move was 0.4%, and would have traded on 73% of the days, on pure
noise. The book itself reports that results jump from one setting to the next.

### Claim to check: Predictions sit on the right dates
- Source: ch. 6, Example 3, published code
- Helps with: platform
- Status: accepted
- Proposed check: compare the last date of the inputs with the last date of the labels

The inputs end in December 2023 and the labels in February 2024. The program pastes the labels' last dates onto the
predictions, so each one is traded about two months late. The equity curve in the book therefore does not show the
model at all. The inputs are also scaled with averages from the whole sample, including the test.

### Decide later: Do the book's results spoil our holdout?
- Source: ch. 6, results of most examples
- Helps with: platform
- Status: accepted
- Settled by: a line in the ranking rules (added on 2026-12-23)
- Revisit: when an idea from chapters 6 to 8 is put forward

Most tests in this chapter run from 2019 to 2024, and the settings were picked on those years. Our sealed period
starts in 2021. An idea chosen because it did well in the book has already seen it. So a result in this book is never
a reason to pick an idea.

### Strategy idea: Stocks when calm, bonds when wild
- Source: ch. 6, Example 4
- Helps with: strategy
- Status: rejected
- Market: stock and long bond funds
- Data needs: daily fund prices, which we have
- Costs: 3 bp each way, few trades
- Likely biases: relies on bonds rising when stocks fall

A rise in volatility leads to lower stock returns because worried investors sell.

Rejected: it failed the comparison in the lesson "The regime switch against doing nothing".

## Exercise

Take any yes-or-no model you find online. Work out the base rate on its own test period before you read its accuracy.

## Answers

### 61% from random numbers

That stocks usually rise. The model gives "up" nearly every time. I repeated it on IVV in dev with 30 sets of random
inputs: 59.1% right on average, against 59.3% for always saying "up". The four ways to prepare the inputs, from 58.5%
to 61.0%, differ only by luck.

For the project: every accuracy is printed next to its base rate, and every model is also trained on random inputs.

### Better than a coin

With the base rate of the same days. Over the full history, always answering "reversal" was right 57.7% of the time. For the test years alone I do not know it, because our rules keep part of them sealed. So 52.8% may or may not beat a constant answer, and the book never says. The book compares with the share of days SPY rose, 54.4%,
which is a different question.

For the project: no accuracy without the base rate of the same days.

Exercise: for the model in Example 2, the base rate of "up" on IVV in dev was 59.3%, and the model reached 59.1%. For the trend model in Example 1, tried on the same fund, it was 54.1% against 50.9%.

### The regime switch against doing nothing

A fixed mix of the same two funds. After costs the switch had a Sharpe of 0.20, 0.47, 0.37 and 0.79 with 1, 2, 3 and 4
years of history. Just holding stocks gave 0.86, and a fixed 60/40 mix gave 1.42. A one-line rule, volatility above
its median, gave 0.63. These are four and a half good years for both funds, so 1.42 is no promise either.

For the project: a timing rule must beat a fixed mix of what it switches between.
