# Strategy idea

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Fade only the moves that had no news

A drop in a stock's price without company news leads to a partial rebound over the next days because impatient sellers
pushed it down and buyers are paid for stepping in. A drop with news should not rebound, since the company is worth less.
The chapter only says that some traders leave out stocks driven by news, such as drug makers and merger targets. The cause
is my addition.

Tested on 2026-12-23 in study 4 (H8). It failed. After costs the Sharpe was 0.56 [0.08, 1.03] in dev (3021 days) and
0.19 [-0.55, 0.92] in val (1259 days). The filter clearly helped in dev; in val the gain could be chance.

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

Tested on 2026-12-23 as study 3 (H7). It failed: Sharpe 0.26 in dev and 0.10 in val, after costs.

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

Tested on 2026-12-23 in study 4 (H9). It failed. After costs the Sharpe was 0.23 [-0.24, 0.71] in dev (3021 days)
and -0.02 [-0.75, 0.72] in val (1259 days). Before costs, moves on earnings days earned clearly more than other big moves.

- Source: QT ch. 7, Mean-Reverting versus Momentum Strategies; ch. 2 says it was the author's first strategy ([record](../qt-07.md))
- Helps with: strategy
- Market: US stocks, best outside the very largest
- Data needs: the time each earnings release reached the public (SEC filings, free) and daily prices
- Costs: 5 bp each way for large stocks, clearly more for smaller ones
- Likely biases: public since the late 1960s; H6, a rough version without earnings dates, failed on large stocks; survivors only

### Equal risk in every asset class

A low weight on calm assets leads to a better return for their risk because many investors cannot borrow, so they buy
risky assets to reach their target. Holding each fund in proportion to one divided by its volatility collects that.
The cause is my addition. It is the same one as in "Own the calm stocks, short the wild ones", tested on asset
classes.

- Source: HOAIT ch. 6, examples 11-15, Example 11; also QT ch. 6 and 7 on leverage ([record](../hoait-06-ex11-15.md))
- Helps with: strategy
- Market: funds for stocks, bonds, property, gold and commodities
- Data needs: daily fund prices, which we have from 2007
- Costs: 3 bp each way with little trading; borrowing costs matter if the calm funds are leveraged
- Likely biases: bonds did very well from 2007 to 2020 as interest rates fell; we chose the funds; few separate bets

### Buy what fell for no shared reason

A stock falling while its peers do not leads to a partial recovery because a hurried seller pushed it down. Taking out the common moves first should leave more of that than a plain past return. The first look on dev is with the answers.

- Source: HOAIT ch. 6, examples 11-15, Example 13 ([record](../hoait-06-ex11-15.md))
- Helps with: strategy
- Market: the 100 most traded US stocks
- Data needs: the lab's daily prices
- Costs: 5 bp each way, about one full change of holdings a month
- Likely biases: buying losers among survivors flatters it; close cousin of H3, which failed; 9 settings already tried on dev

## Proposed, not reviewed yet

Nothing yet.
