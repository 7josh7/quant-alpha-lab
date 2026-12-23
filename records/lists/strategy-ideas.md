# Strategy idea

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Fade only the moves that had no news

A drop in a stock's price without company news leads to a partial rebound over the next days because impatient sellers
pushed it down and buyers are paid for stepping in. A drop with news should not rebound, since the company is worth less.
The chapter only says that some traders leave out stocks driven by news, such as drug makers and merger targets. The cause
is my addition. The filter itself has not been tested here.

- Source: QT ch. 3, Strategy Refinement ([record](../qt-03.md))
- Helps with: strategy
- Market: liquid large US stocks
- Data needs: the lab's daily prices, plus the time of each company filing (SEC, free) and earnings dates
- Costs: 5 bp each way. H3 broke even at about 8 bp in dev and less in val. Fewer trades do not make each one cheaper.
- Likely biases: it refines H3 and H4, which failed, after val was seen, so it needs fresh data; survivors only; filings miss some news

### Own the calm stocks, short the wild ones

A stock with a high beta leads to a return too low for its risk because many investors want more market exposure but cannot
or may not borrow, so they buy risky stocks instead and push up their prices. The chapter says the market keeps
underpricing the risk of such stocks, and gives one unpublished paper as evidence. The cause is my addition; it is the
usual academic one. Both sides must carry the same beta, or the test only measures the market.

- Source: QT ch. 7, Is It Better to Have a High-Leverage versus a High-Beta Portfolio ([record](../qt-07.md))
- Helps with: strategy
- Market: liquid large US stocks
- Data needs: the lab's daily prices
- Costs: 5 bp each way, monthly trading, so costs matter little; the leverage on the calm side has a borrowing cost
- Likely biases: wild companies that failed are missing from our file, which hurts the short side; very well known since the 1970s; it may only be a bet on dull industries and falling interest rates

### Drift after earnings news, done properly

A surprise in earnings leads to a further move in the same direction over the next weeks because investors take in the news
slowly and large funds spread their orders over many days. H6 could not tell earnings from other news. The surprise can
be measured by the price move on the day itself, so no analyst forecasts are needed.

- Source: QT ch. 7, Mean-Reverting versus Momentum Strategies; ch. 2 says it was the author's first strategy ([record](../qt-07.md))
- Helps with: strategy
- Market: US stocks, best outside the very largest
- Data needs: the time each earnings release reached the public (SEC filings, free) and daily prices
- Costs: 5 bp each way for large stocks, clearly more for smaller ones
- Likely biases: public since the late 1960s; H6, a rough version without earnings dates, failed on large stocks; survivors only

## Proposed, not reviewed yet

Nothing yet.
