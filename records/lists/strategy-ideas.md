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

## Proposed, not reviewed yet

Nothing yet.
