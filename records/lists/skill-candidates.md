# Skill candidate

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Match live orders with the backtest

Each day, run the backtest on the latest data and compare its orders with the ones the live program sent. Sort every
difference into one of four causes: a bug, a price that was not available in time, trading cost, or a person stepping in.
Anything left over is a bug you have not found. Decided in the QT
review (#12): build it when an idea reaches paper trading, not before.

- Source: QT ch. 5, Testing Your System by Paper Trading ([record](../qt-05.md))
- Helps with: platform
- Expected uses: 20 (once each trading day in the first month of paper trading)

### Have a second builder repeat the backtest

Give someone who has not seen the code only the written rule and the raw prices. Let them build the backtest from
nothing. Compare the daily positions first, then the returns. Any difference is either a bug or a rule that was not
written down clearly. The author calls this extremely helpful. In this book it would have caught the disagreements between
languages in chapters 3, 6 and 7. Here, a different AI model can be the second builder.

Decided in the QT review (#12): it is now a required step in `docs/ranking-ideas.md`. No separate skill until it has been
done once.

- Source: QT ch. 6, Model Risk ([record](../qt-06.md))
- Helps with: platform
- Expected uses: 3 (each idea that is about to open the holdout, H4 plus its filter first)

## Proposed, not reviewed yet

Nothing yet.
