# Decide later

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Pay for data with delisted companies?

The chapter offers cheaper ways out: save prices yourself from now on, or test only on recent years. The first takes years
to be useful. The second makes the bias smaller but does not remove it, and leaves fewer days to test on.

- Source: QT ch. 3, Are the Data Survivorship-Bias Free? ([record](../qt-03.md))
- Helps with: platform
- Settled by: one idea worth the money, and a seller who confirms delisted companies, official opening prices and the cost
- Revisit: when an idea passes dev and val

### Which paper trading account

The chapter names Alpaca, Interactive Brokers and Oanda as offering one. Only the user can open the account. The author's
best argument for having two brokers is that you can compare the prices they get you, which is the only way to measure
your own trading cost.

- Source: QT ch. 4, Choosing a Brokerage or Proprietary Trading Firm ([record](../qt-04.md))
- Helps with: platform
- Settled by: an idea that has passed its tests, and whether the account can place orders in the opening auction
- Revisit: when an idea has passed, before any real money

### Is the data ready in time?

The author needed about 35 minutes each morning to fetch data and send orders. H4 needs the opening price to choose its
trades and is then assumed to trade at that same price. No chain is that fast. It would have to use prices from just before
the open, which our file does not have.

- Source: QT ch. 5, Testing Your System by Paper Trading ([record](../qt-05.md))
- Helps with: platform
- Settled by: timing the whole chain from the last price needed to the order being accepted
- Revisit: before paper trading anything that trades at the open

### Add position sizing to the lab

Sizing cannot rescue a strategy without an edge, and no idea has passed. When one does, start from the low end of the
Sharpe's 90% range instead of the middle, take half-Kelly from that, and cap it by the worst day.

- Source: QT ch. 6, Risk Management ([record](../qt-06.md))
- Helps with: platform
- Settled by: the first idea that passes all its tests
- Revisit: before that idea is paper traded

### Is the profit only a known factor?

A strategy can look new and still be the market or momentum in disguise. The check is one regression.

- Source: QT ch. 7, Factor Models ([record](../qt-07.md))
- Helps with: platform
- Settled by: the user's yes to downloading the free factor file (about 1 MB)
- Revisit: before any new idea is called a success, and above all before the one on calm stocks

### Use QuantConnect as the test without missing companies?

It could replace the paid price file for ideas that trade monthly or on events. It would also be a real second test, since
their program, prices and cost model share nothing with ours.

On 2026-12-23 the user opened a free account and chose to use it now, before any idea passed. Study 5 tests H9 there, because study 4
could not test it on companies that failed. This is not a second test: H9 did not pass the first. An agent may not work the
website, and the free plan has no official connection for one, so the user starts each run.

- Source: HOAIT ch. 1, Assets and Derivatives ([record](../hoait-01.md))
- Helps with: platform
- Settled by: the user opening a free account, and one small test that shows a known failed company in the data
- Revisit: when study 5 has run

### Do the book's results spoil our holdout?

Most tests in this chapter run from 2019 to 2024, and the settings were picked on those years. Our sealed period
starts in 2021. An idea chosen because it did well in the book has already seen it. So a result in this book is never
a reason to pick an idea.

- Source: HOAIT ch. 6, examples 1-5, results of most examples ([record](../hoait-06-ex01-05.md))
- Helps with: platform
- Settled by: a line in the ranking rules (added on 2026-12-23)
- Revisit: when an idea from chapters 6 to 8 is put forward

### Does a volatility forecast need a model?

On our 11 funds in dev I compared forecasts of the next six days' volatility. The average of the last 6, 21 and 63
days had the smallest error (0.357 in logs), then 21 days (0.374), then 63 days (0.383). A fitted model on the 63-day
figure, close to the book's, was the worst (0.448). It uses fewer inputs than the book's, so this is not a full test
of it.

- Source: HOAIT ch. 6, examples 11-15, Example 11 ([record](../hoait-06-ex11-15.md))
- Helps with: platform
- Settled by: the check below; use simple averages until something beats them
- Revisit: when position sizing is added

### Should ideas be combined, and how?

Start from an equal mix, then one divided by volatility. A model must beat both.

- Source: HOAIT ch. 8, Conditional Portfolio Optimization ([record](../hoait-08.md))
- Helps with: platform
- Settled by: having two ideas that pass; until then there is nothing to combine
- Revisit: when a second idea passes dev and val

### Use a language model to read filings?

The setup in the book costs about $7,300 a month if left running. We would not need it: earnings dates and figures
exist as tables. A model may also know what happened after the filing, which spoils any backtest before its training
date.

- Source: HOAIT ch. 9, Question Answering Using a Retrieval Augmented Application ([record](../hoait-09.md))
- Helps with: strategy
- Settled by: whether an idea needs text that no table offers
- Revisit: when the earnings news idea is tested

## Proposed, not reviewed yet

Nothing yet.
