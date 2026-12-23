# HOAIT ch. 3: Problem Definition

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

A short chapter: say what you predict, for whom, over what time and under which limits. It gives three outline cases and no results.

Terms used below. **Target**: the number a model learns to predict. **R squared**: the share of the ups and downs in the target
that the prediction explains; 1 is perfect.

## Not read

Nothing. The chapter has no figures, tables or code.

## Entries

### Lesson: Predicting tomorrow's price
- Source: ch. 3, Case Study 1
- Helps with: both
- Status: accepted

The first case predicts a stock's closing price for the next day. Take the simplest model there is: tomorrow's price equals
today's. For the fund IVV on dev, guess its R squared. Would you trade on it?

### Skill candidate: Define the prediction before the model
- Source: ch. 3, Problem Definition
- Helps with: platform
- Status: rejected
- Expected uses: 3 (each model-based idea)

Write down the target, the horizon, the inputs, the limits and the simplest rival before training anything.

Rejected: registering an idea already forces this. The missing part, a simple rival, is in the rule below.

## Exercise

Rewrite the first case so that its target could earn money. Name the target, the simplest rival and the cost it must beat.

## Answers

### Predicting tomorrow's price

It is 0.9986, with a typical error of 0.89%, and it is useless. The model never says up or down. Prices drift slowly, so
yesterday's price explains nearly all of the level. The same trap makes many published price charts look brilliant: the
forecast line follows the real one a day late.

Exercise: predict the return from tomorrow's open to the next open, minus the market's. The rival is a forecast of zero. The gain
per trade must beat 10 bp for a round trip in a large stock.

For the project: models predict returns, never prices. Each result is shown next to the simplest rival, on the same days.
