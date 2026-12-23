# HOAIT ch. 5: Model Choice, Training, and Application

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Eighteen kinds of model, each with a small example on invented data. Use it to look up what a model is for. The scores say nothing about markets.

Terms used below. **Regime**: a spell in which the market behaves in one way, such as calm or wild. **Smoothed** estimate: one
that uses the whole sample, including later days. **Filtered** estimate: one that uses only the days up to then.

## Not read

- Figures, which the page tool returns only as captions.
- The book's text from the ranking example to the end, because the page tool cuts off there. I read the published code for that
  part: ranking, clustering, OpenAI, Chronos and FinBERT.

## Entries

### Lesson: The regime model that knew
- Source: ch. 5, Hidden Markov Models; also Markov Switching Dynamic Regression
- Helps with: both
- Status: accepted

I fitted the chapter's two-state model to the fund IVV on dev and held it only when yesterday was labelled calm. The Sharpe
rose from 0.25 to 1.16. The labels were from yesterday, so I never used today's. Would you trade it?

### Lesson: The curve it could not continue
- Source: ch. 5, Support Vector Machines Regression with Wavelet Forecasting
- Helps with: both
- Status: accepted

The example learns a wave and scores an R squared of 0.92. I kept the model and the wave, but tested on the last fifth of the
wave instead of on points picked at random. What happens to the score, and what does "forecasting" mean in the book's version?

### Claim to check: The Chronos example measures forecast error
- Source: ch. 5, Amazon Chronos, published code
- Helps with: platform
- Status: accepted
- Proposed check: compare the dates of the forecast with the dates of the values it is scored against

The program forecasts the 30 days after the series ends, then scores them against the last 30 days before it ends. The two do
not cover the same dates, so the printed error means nothing. It also scores one group of draws instead of the
median that it plots. Look for the same mistake in chapter 6, example 18.

### Claim to check: The ranking example learns within groups
- Source: ch. 5, LGBRanker Ranking, published code
- Helps with: platform
- Status: accepted
- Proposed check: print the group of each training row next to the group sizes passed to the model

The model is told that each run of eight rows is one group. The rows were shuffled before, and the first eight came from
seven different groups. It still works here because one formula made every score. With stocks grouped by month it
would compare stocks from different months.

### Claim to check: FinBERT with two labels
- Source: ch. 5, FinBERT, published code
- Helps with: strategy
- Status: accepted
- Proposed check: read the label list in the model's own settings file (done on 2026-12-23)

The published FinBERT has three labels, in this order: positive, negative, neutral. The program asks for two and names them
negative and positive. So the names are wrong, and the last layer does not fit the saved weights. I did not run it. Example 19
in chapter 6 has a related mistake.

## Exercise

Take the calm-or-wild model. Refit it once a year on past days only, and use the filtered label from the day before. Compare it
with holding the fund over the same days.

## Answers

### The regime model that knew

No. Each smoothed label is worked out from the whole sample. Yesterday's label already knows whether a storm followed. With filtered
labels the Sharpe was 0.41, and even that used settings fitted on all of dev.

Exercise: after the first 500 days, refitting yearly gave 1.02 against 0.91 for just holding. The cheating version gave
1.39 on the same days. A gap of 0.11 over six and a half years is far too small to tell from luck.

For the project: any fitted label must come from past days only. Our cut-off test catches this mistake, because
smoothed labels move when later days are removed. So run it on every model, not only on trading rules.

### The curve it could not continue

It falls from 0.92 to 0.33. With random points the model fills gaps between neighbours it has seen on both sides, which is
filling in, not forecasting. The input is also just the position in time, so there is no past for it to learn from.
The CNN example has the same fault: its input is one number, so its layers have no pattern to look at.

For the project: "tested out of sample" counts only when every test day comes after every training day.
