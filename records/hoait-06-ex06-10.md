# HOAIT ch. 6, examples 6-10: Applied Machine Learning

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Dividend stocks, stock splits, stop-losses, searching for pairs, and ranking stocks by company figures.

Terms used below. **Stop-loss**: an order that sells once the price falls to a set level. **Cointegrated**: two prices
whose difference keeps coming back. **Learning to rank**: training a model to put items in order.

## Not read

- The figures, including every results sheet.
- The book's text from the end of Example 8 to the end of Example 10, apart from the opening of Example 10. The page tool would not return it. I read the published
  programs, their notes and printed output instead.

## Entries

### Lesson: Do stops help?
- Source: ch. 6, Example 8
- Helps with: both
- Status: accepted

The book buys Coca-Cola each week with a stop-loss. 17 of 20 stop distances beat holding without one. I ran the same
rule on 406 stocks from 2000 to 2015 with a stop 5% below. For what share of them do you think the stop raised the
Sharpe?

### Lesson: Thirty pairs out of 1,395
- Source: ch. 6, Example 9
- Helps with: both
- Status: accepted

The search tests 1,395 pairs of stocks, each in both directions, and keeps the better result if its p-value is below
1%. 42 pass this step, and 30 pass the rest. How many of the 42 would you expect if no pair were real?

### Claim to check: The ranking model learns from company figures
- Source: ch. 6, Example 10, published code
- Helps with: platform
- Status: accepted
- Proposed check: rebuild the sorting step with a stock number in each row, and see if the order survives

The program sorts the inputs by date, then pairs them with the answers by position. The sort does not keep the order
of the stocks within a day. In my rebuild with 100 stocks and 230 days, 1% of the rows kept their place, which is what
chance gives. If their version of the tool did the same, the model was trained on shuffled answers, and its Sharpe of
0 to 0.45 is what a random pick of large stocks earned. A drop from 0.45 to 0.09 after a small change of settings fits
that.

### Claim to check: The dividend model fits well
- Source: ch. 6, Example 6, published code
- Helps with: platform
- Status: accepted
- Proposed check: score each company's model on dividends it has not seen

Each company gets its own decision tree of unlimited depth, trained on at most a few dozen past dividends. The fit it
plots is measured on the same data. A tree without limits can memorise nearly all of that, so a high score says
nothing.

### Strategy idea: Buy stocks around a split
- Source: ch. 6, Example 7
- Helps with: strategy
- Status: rejected
- Market: US technology stocks
- Data needs: dates on which splits were announced
- Costs: 5 bp each way for large stocks, far more for small ones doing reverse splits
- Likely biases: few events, and a model with two inputs trained on about four years of them

A split announcement leads to higher prices because small investors find the stock easier to buy.

Rejected: the program does not trade the announcement. As far as I know its warning arrives the day before the split
takes effect, weeks after the news. We also have no announcement dates.

## Exercise

Repeat the stop-loss test for one stock you know, with stops at 2%, 5% and 10%. Assume that a stock which opens below
the stop is sold at the open, not at the stop.

## Answers

### Do stops help?

For 15%. The typical stock lost 0.12 of Sharpe, and the average cost was 12 bp a week. Stops of 1% to 10% all hurt at
least 80% of the stocks. Coca-Cola happened to be one of the few that gained, from 0.35 to 0.38. One warning: our file
holds companies that survived, so falls were followed by recoveries more often than in real life. That makes stops
look worse than they are. QT ch. 6 gives the reason: a stop helps a trend strategy and hurts a reversal one, and these
stocks tend to bounce.

For the project: a stop is a trading rule like any other. Test it on many stocks, with fills at the open after a gap.

### Thirty pairs out of 1,395

About 27. I made unrelated price pairs that share only the market, and 1.9% passed the same step, because the better
of two tries is kept. So perhaps two thirds of the finds are luck. The later steps do not help much, since they use
the same three years. The program never tests the 30 pairs on later data.

For the project: a search reports how many finds chance would give, and finds count only on later data.
