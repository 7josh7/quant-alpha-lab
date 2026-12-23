# Decide later

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Pay for data with delisted companies?

The chapter offers cheaper ways out: save prices yourself from now on, or test only on recent years. The first takes years
to be useful. The second makes the bias smaller but does not remove it, and leaves fewer days to test on.

- Source: QT ch. 3, Are the Data Survivorship-Bias Free? ([record](../qt-03.md))
- Helps with: platform
- Settled by: one idea worth the money, and a seller who confirms delisted companies, official opening prices and the cost
- Revisit: when the shortlist of ideas is chosen, before the H4 study starts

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

- Source: HOAIT ch. 1, Assets and Derivatives ([record](../hoait-01.md))
- Helps with: platform
- Settled by: the user opening a free account, and one small test that shows a known failed company in the data
- Revisit: when an idea with few trades passes dev and val here

## Proposed, not reviewed yet

Nothing yet.
