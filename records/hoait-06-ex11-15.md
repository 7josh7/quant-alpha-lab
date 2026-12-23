# HOAIT ch. 6, examples 11-15: Applied Machine Learning

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Sizing by expected volatility, cheaper order timing, reversal after removing common moves, and two direction models.

Terms used below. **Principal components**: the few common movements that explain most of what a group of stocks does.
**Residual**: what is left of a stock's move after taking those out. **Contract multiplier**: how many units one
futures contract stands for.

## Not read

- The figures, including every results sheet.
- The book's text of these examples apart from their openings (none of Example 11). The page tool would not return it. I read the published programs, their notes and printed output instead.

## Entries

### Lesson: Every setting made money
- Source: ch. 6, Example 13; the same remark is made for Examples 11 and 15
- Helps with: both
- Status: accepted

The notes for this strategy say that all combinations of settings were profitable. It buys, once a month, the stocks
that fell furthest below what the common moves explain. It is called statistical arbitrage. What does it never do, and
why does that matter?

### Lesson: Saving 65 cents, risking 50 dollars
- Source: ch. 6, Example 12
- Helps with: both
- Status: accepted

A model waits to sell 10 bitcoin until it expects a lower cost, and saves $6,888 on 366 trades. That is about $19 a
trade, on roughly $290,000. The notes say most delayed orders filled within 90 minutes. What is missing from that sum?

### Lesson: The answer inside the question
- Source: ch. 6, Example 15, published code
- Helps with: platform
- Status: accepted

The input is a stock's move from open to close on days up to today. The answer is its return over the next month.
While the program runs, it measures that month from today's open. What is wrong, and would our cut-off test find it?

### Claim to check: Weights follow expected volatility
- Source: ch. 6, Example 11, published code
- Helps with: platform
- Status: accepted
- Proposed check: print the final weights and compare them with one divided by volatility

The program divides each weight by the contract multiplier. As far as I know, the platform's order function already
allows for that. If so, the Dow contract (multiplier 5) gets 2,000 times more weight for the same risk than natural
gas (10,000). With rough volatilities, about 60% of the money goes to the Dow and nearly none to energy. A comment in
the code fits this: with the intended total of 1, only a few contracts trade.

### Strategy idea: Equal risk in every asset class
- Source: ch. 6, Example 11; also QT ch. 6 and 7 on leverage
- Helps with: strategy
- Status: accepted
- Market: funds for stocks, bonds, property, gold and commodities
- Data needs: daily fund prices, which we have from 2007
- Costs: 3 bp each way with little trading; borrowing costs matter if the calm funds are leveraged
- Likely biases: bonds did very well from 2007 to 2020 as interest rates fell; we chose the funds; few separate bets

A low weight on calm assets leads to a better return for their risk because many investors cannot borrow, so they buy
risky assets to reach their target. Holding each fund in proportion to one divided by its volatility collects that.
The cause is my addition. It is the same one as in "Own the calm stocks, short the wild ones", tested on asset
classes.

### Strategy idea: Buy what fell for no shared reason
- Source: ch. 6, Example 13
- Helps with: strategy
- Status: accepted
- Market: the 100 most traded US stocks
- Data needs: the lab's daily prices
- Costs: 5 bp each way, about one full change of holdings a month
- Likely biases: buying losers among survivors flatters it; close cousin of H3, which failed; 9 settings already tried on dev

A stock falling while its peers do not leads to a partial recovery because a hurried seller pushed it down. Taking out
the common moves first should leave more of that than a plain past return. Both sides must be traded. The first look
on dev is below.

### Decide later: Does a volatility forecast need a model?
- Source: ch. 6, Example 11
- Helps with: platform
- Status: accepted
- Settled by: the check below; use simple averages until something beats them
- Revisit: when position sizing is added

On our 11 funds in dev I compared forecasts of the next six days' volatility. The average of the last 6, 21 and 63
days had the smallest error (0.357 in logs), then 21 days (0.374), then 63 days (0.383). A fitted model on the 63-day
figure, close to the book's, was the worst (0.448). It uses fewer inputs than the book's, so this is not a full test
of it.

## Exercise

Take one of the "profitable at every setting" strategies. Subtract the return of an equal mix of the stocks it could
have bought. How many settings are still profitable?

## Answers

### Every setting made money

It never sells short, so it always holds the market, which rose. I rebuilt it on dev with nine settings. The buying
side alone had a Sharpe from 0.13 to 0.77, all positive. Holding the whole group of 100 gave 0.55. After subtracting
that, the nine ran from -0.43 to 0.68, and with the short side from -0.40 to 0.82, before costs. The nine are not
independent tests, since they trade much the same stocks. The signal also moves with the plain five-day return
(correlation about 0.6), so it is close to H3.

For the project: a strategy that only buys is always shown minus an equal mix of the stocks it chose from.

### Saving 65 cents, risking 50 dollars

The price itself. The program counts only the spread and fees. By my estimate, bitcoin in 2023 typically moved about
half a percent in 90 minutes, or $1,500 on this trade, some 80 times the saving. That may cancel out on average, but
it adds risk, and if the price tends to move while you wait the saving is gone. For each $10,000 that is 65 cents
saved, against a typical move of $50. The spread is also both an input and the assumed cost, so the model mostly
learns to read it back.

For the project: measure trading cost from the moment of the decision, so waiting is never free.

### The answer inside the question

Today's move from open to close is in both the input and the answer. The model learns "a stock that rose today rises
over the month", partly because today is counted as part of the month. When it trades, today is already over. The
first batch of answers is measured from the next open, which is right, so the two batches even disagree. The cut-off
test misses it, since no future data reaches a trade. The model is just trained on the wrong thing.

For the project: an answer starts at the first price we could trade after the inputs are known. Assert it in code.
