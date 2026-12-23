# Claim to check

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Three months from start to a profitable strategy

The author found, tested and started trading a first strategy in three months, with $100,000, and it made money in its
first month. One good month proves nothing: a strategy with no edge has one about half the time. Chapter 6 adds that the
first year ended with a small overall loss, after one large mistake. The author also came to this after years of
professional research, which had lost money for the firms.
What holds up is the order of work: finding ideas is quick, and testing them honestly is what takes the time.

- Source: QT ch. 1, The Way Forward ([record](../qt-01.md))
- Helps with: strategy
- Proposed check: none possible from the book; it gives no trade record. Use it as an estimate of effort, not of odds.

### Biased data did little harm to intraday strategies

The author and a friend made money for years while testing on lists of surviving companies, and the author guesses that
trading only within the day is why. This matters for H4, our only intraday idea. The guess sounds reasonable: a company
rarely disappears between the open and the close. But it is a guess from people whose strategies worked. H4 buys the
largest falls at the open, which is where failing companies would show up.

- Source: QT ch. 2, Your Trading Capital ([record](../qt-02.md))
- Helps with: platform
- Proposed check: rerun H4 on data with delisted companies and compare

### Machine learning works better on your own trades

The author says models that predict prices kept failing in live trading, and that three things help: targets that do not
react to being predicted, clean inputs dated as they were known, and predicting whether your own signal will win. The
chapter gives no numbers and the author sells such a service. Our own test found no benefit that beat a one-line rule.

- Source: QT ch. 2, Artificial Intelligence and Stock Picking ([record](../qt-02.md))
- Helps with: strategy
- Proposed check: already run once here, as study 2. Judge it again after HOAIT ch. 8, which gives the full method.

### The gold pair trade is free of data snooping

Data snooping means tuning on luck. Two problems, both visible on the page:
- The test cannot carry that conclusion. The lesson "What 133 good days prove" asks you to work out why.
- The text says a position is held until the gap shrinks to 1 standard deviation. The MATLAB and Python code start the
  position columns at zero, not "missing", so the step that carries positions forward has nothing to fill. Python then
  holds only while the gap is beyond 2. MATLAB does the same if its fill function, which is not shown, does what its name
  says. The R code holds correctly. This may explain the different training Sharpes: 2.08, 1.92 and 2.33.

The text also says costs matter little here, but never measures them.

- Source: QT ch. 3, Example 3.6 ([record](../qt-03.md))
- Helps with: strategy
- Proposed check: download GLD and GDX for 2006-2007, run the rule with and without holding the position until its exit, subtract costs and count the round trips in the 133 test days

### Trading at the open rescues one-day reversal

The book says the result turns "very positive" but prints no number. As described, the program uses the opening price to
choose the trade and also trades at that price. It is one change, tried on one year, with no reason given.
The starting point is shaky too. The same strategy and year give a Sharpe before costs of 0.25 in MATLAB, 0.96 in Python
and 0.42 in R. MATLAB sizes positions differently from the other two; I could not explain the gap between Python and R.
All three agree that it loses heavily after costs (-3.19, -2.16, -3.38), and so does our H2.

- Source: QT ch. 3, Example 3.8 ([record](../qt-03.md))
- Helps with: both
- Proposed check: register it first, then run it on dev twice: filled at the same open that gives the signal, and filled at that day's close. If the profit needs the first, it is not real.

### Survivorship turns -42% into +388%

The averages are right for the prices printed. But most of the 388% comes from one stock, NEOF, shown going from 0.875 to
27.9. Its yearly report says it merged ten shares into one in August 2001, so the true gain is about 219%, not 3,089%.
With that fixed, the total is about 101%. The lesson stands, but the size does not.
I also suspect that other prices were adjusted for later splits. URBN's 1.0156 is exactly 8.125 divided by 8, which would
fit three later two-for-one splits; its split dates still need checking. If so, the "lowest-priced" list was picked with
future information.

- Source: QT ch. 3, Example 3.3 ([record](../qt-03.md))
- Helps with: platform
- Proposed check: rebuild both lists from prices as they were in January 2001, with delisted companies

### The worst loss was 10.53%

A drawdown is the fall from the highest point so far. The Excel steps and Figure 3.1 say 10.53%; the MATLAB comment and
the Python output say 9.53%. The second is right: 10.53% is the same fall divided by the low point, not the high.
Worse, the printed Excel and MATLAB formulas take the largest of numbers that are never above zero, so they always
answer 0: no risk at all. Python and R take the smallest, which is correct. So does the lab's `max_drawdown`.

- Source: QT ch. 3, Example 3.5 ([record](../qt-03.md))
- Helps with: platform
- Proposed check: run any drawdown code you copy on returns of +10%, -50%, +20%. The answer must be a 50% loss.

### A retail account carries no broker bankruptcy risk

Table 4.1 says "no risk", because accounts are insured by SIPC, the US body that protects customers of failed brokers.
That is too strong. The cover stops at $500,000 per customer, of which $250,000 for cash. It replaces what goes missing
when a broker fails, not trading losses, and it leaves out ordinary futures and currency accounts.

- Source: QT ch. 4, Table 4.1 ([record](../qt-04.md))
- Helps with: platform
- Proposed check: done; SIPC's own page, https://www.sipc.org/for-investors/what-sipc-protects, contradicts it

### Four times leverage within the day

The chapter gives retail accounts 2 times leverage overnight and 4 times within the day. It leaves out the rule that came
with that: for years, frequent day traders in the US needed at least $25,000 in the account. That rule has now been
replaced. FINRA's notice says the new intraday margin standard took effect on 4 June 2026, with brokers given until
20 October 2027 to move over. So the answer depends on the broker for now. H4 trades within the day, so it is the idea
this touches.

- Source: QT ch. 4, Business Structure ([record](../qt-04.md))
- Helps with: strategy
- Proposed check: read FINRA Regulatory Notice 26-10 and the broker's own margin page before planning any intraday idea

### Short sales were only realistic from 2007 to 2010

The chapter says that backtests which short stocks are inflated before mid-2007 and again after February 2010, because
of uptick rules. The first half is fair. The second is overstated. The newer rule applies to a stock only after it has
fallen 10% from the previous close, for the rest of that day and the next, and brokers had until November 2010 to comply.
H4 shorts stocks that open higher, so the newer rule rarely touches it: I counted 102 of its 10,955 short trades from
November 2010 to 2020, or 1%, and they lost a little. The older rule matters more, since 36% of its shorts came before
July 2007. The chapter also leaves out the ban on shorting financial stocks in autumn 2008.

- Source: QT ch. 5, Why Does Actual Performance Diverge from Expectations ([record](../qt-05.md))
- Helps with: platform
- Proposed check: done for the newer rule, see below. The older rule would need trade-by-trade prices.

### Stripping parameters exposes data snooping

If the simplified backtest falls apart, the chapter blames snooping; if it stays reasonable, bad luck. No evidence is
given. A strategy could also fail because its edge has gone, as H4's seems to have done, and a simpler version would still
look good on old data.

- Source: QT ch. 5, Why Does Actual Performance Diverge from Expectations ([record](../qt-05.md))
- Helps with: platform
- Proposed check: simulate strategies with and without an edge, simplify each, and see whether the drop tells them apart

### Short RTH, buy the other two funds

The sums are right for the printed inputs. But the R version gives other answers than MATLAB and Python for the same three
funds: leverages of 1.24, 1.99 and -1.99 instead of 1.29, 1.17 and -1.49, and growth of 19.2% instead of 15.3%. The likely
cause is one line that merges the dates: it adds the second fund's dates twice and never the third's. The program then
averages each fund over different days. The book prints both results without comment. The lesson is larger than the bug:
a small change in the input days moved one leverage by 70%.

- Source: QT ch. 6, Example 6.3 ([record](../qt-06.md))
- Helps with: platform
- Proposed check: fix the line named below in the R code and see whether it matches the other two languages

### Lower the leverage as losses build up

The chapter prefers this to shutting a model down after a large loss. The cost of the method is in the lesson on six-month
sizing. Neither the benefit nor the cost is measured in the book.

- Source: QT ch. 6, Model Risk ([record](../qt-06.md))
- Helps with: platform
- Proposed check: simulate strategies whose edge disappears halfway; compare shrinking by a rule with a fixed size and with a stop date set beforehand

### Python's statistics packages cannot be trusted

The book blames Python because its cointegration test disagrees with MATLAB and R. The printed output says something else:
- MATLAB finds a hedge ratio of 1.6766 and Python 1.6310. That is the same simple sum on supposedly the same 252 days, so
  their inputs were not the same.
- The R output shows 378 degrees of freedom. A fit on 252 days cannot have more than 252, so R used the whole file.
- When Python gets the whole file, in Example 7.5, it finds a cointegrated pair too (p = 0.018).
- R ran a different kind of test, which also uses the other fund's daily moves.

So the programs disagree about which days they were given, not about statistics. The Python comment "only 1.8%" sits above a
printed 34%, a leftover from the longer run.

- Source: QT ch. 7, Example 7.2 ([record](../qt-07.md))
- Helps with: platform
- Proposed check: run all three on the same 252 days with the same settings

### Rounding explains 2% against 4%

MATLAB earns 2% a year with a Sharpe of 0.21; Python and R earn 4% with 0.58. The book calls the gap rounding. It is not:
MATLAB ranks stocks on one day of factor returns, the other two on a full year. Also, the R output matches Python's to
16 digits, although the two programs use different days and buy a different number of stocks (52 against 49). It must have
been copied.

- Source: QT ch. 7, Example 7.4 ([record](../qt-07.md))
- Helps with: platform
- Proposed check: done for Python and R with made-up returns; see the lesson on the PCA program

### Machine-chosen settings beat fixed ones

Each day a model picks the settings of a gold strategy that it expects to do best. Out of sample the Sharpe rises from 1.95 to
2.33 over three years. The difference is well within luck. The numbers do not fit together: yearly returns of 17.29%
and 19.77% make about 61% and 72% over three years, not the stated 73% and 83%. It trades on one-minute prices and never mentions
costs. The author sells the service.

- Source: QT ch. 7, Example 7.1 ([record](../qt-07.md))
- Helps with: strategy
- Proposed check: judge again with HOAIT, which covers the method at more length; then compare it with one simple rule

### Natural gas won 14 years in a row

The table shows losses in 2009, 2010, 2012 and 2015. The 12 years used to find the trade gained $3,400 a year on average.
The ten later years lost $380 a year. The gasoline box makes the same slip: it says every year since 1995 made money, while
its table shows losses in 2009 and 2012. The main text has the right count, 19 of 21.

- Source: QT ch. 7, A Seasonal Trade in Natural Gas Futures ([record](../qt-07.md))
- Helps with: strategy
- Proposed check: done, from the book's own table

### Every constraint lowers returns

Adding a limit can only lower the best result on the data you optimise. The author applies this to real trading, where it
does not follow. When the inputs are guesses, limits can help, because they stop you from betting heavily on a wrong
guess. Chapter 6 shows it: a size held between 0 and 4 times did much better than free Kelly sizing.
The advice that long-only strategies are more profitable also needs care. Much of that profit is the market itself.

- Source: QT ch. 8, Can Independent Traders Succeed ([record](../qt-08.md))
- Helps with: platform
- Proposed check: on dev, compare H5 as it is with a version that holds each industry at zero, once we have industry data

### A perfect test score shows overfitting

The wine example scores 97.2% in cross-validation and 100% on one test of 36 wines. The book sees a sign of overfitting. A
model with a true rate of 97.2% gets a perfect 36 about 36% of the time, so the score shows only that 36 is few. Overfitting
shows as a good score on training data and a poor one on test data.

- Source: HOAIT ch. 4, Splitting of Dataset ([record](../hoait-04.md))
- Helps with: platform
- Proposed check: work out how often a model that is right 97.2% of the time gets 36 out of 36

### The Chronos example measures forecast error

The program forecasts the 30 days after the series ends, then scores them against the last 30 days before it ends. The two do
not cover the same dates, so the printed error means nothing. It also scores one group of draws instead of the
median that it plots. Look for the same mistake in chapter 6, example 18.

- Source: HOAIT ch. 5, Amazon Chronos, published code ([record](../hoait-05.md))
- Helps with: platform
- Proposed check: compare the dates of the forecast with the dates of the values it is scored against

### The ranking example learns within groups

The model is told that each run of eight rows is one group. The rows were shuffled before, and the first eight came from
seven different groups. It still works here because one formula made every score. With stocks grouped by month it
would compare stocks from different months.

- Source: HOAIT ch. 5, LGBRanker Ranking, published code ([record](../hoait-05.md))
- Helps with: platform
- Proposed check: print the group of each training row next to the group sizes passed to the model

### FinBERT with two labels

The published FinBERT has three labels, in this order: positive, negative, neutral. The program asks for two and names them
negative and positive. So the names are wrong, and the last layer does not fit the saved weights. I did not run it. Example 19
in chapter 6 has a related mistake.

- Source: HOAIT ch. 5, FinBERT, published code ([record](../hoait-05.md))
- Helps with: strategy
- Proposed check: read the label list in the model's own settings file (done on 2026-12-23)

### The wavelet model forecasts currencies

I ran the published forecaster on 150 random series. Its typical error was 2.8 times that of saying "no change". It
expected a move of 1.1% on average where the real move was 0.4%, and would have traded on 73% of the days, on pure
noise. The book itself reports that results jump from one setting to the next.

- Source: HOAIT ch. 6, examples 1-5, Example 5 ([record](../hoait-06-ex01-05.md))
- Helps with: platform
- Proposed check: feed the forecaster random price series, then compare it with a forecast of no change

### Predictions sit on the right dates

The inputs end in December 2023 and the labels in February 2024. The program pastes the labels' last dates onto the
predictions, so each one is traded about two months late. The equity curve in the book therefore does not show the
model at all. The inputs are also scaled with averages from the whole sample, including the test.

- Source: HOAIT ch. 6, examples 1-5, Example 3, published code ([record](../hoait-06-ex01-05.md))
- Helps with: platform
- Proposed check: compare the last date of the inputs with the last date of the labels

### The ranking model learns from company figures

The program sorts the inputs by date, then pairs them with the answers by position. The sort does not keep the order
of the stocks within a day. In my rebuild with 100 stocks and 230 days, 1% of the rows kept their place, which is what
chance gives. If their version of the tool did the same, the model was trained on shuffled answers, and its Sharpe of
0 to 0.45 is what a random pick of large stocks earned. A drop from 0.45 to 0.09 after a small change of settings fits
that.

- Source: HOAIT ch. 6, examples 6-10, Example 10, published code ([record](../hoait-06-ex06-10.md))
- Helps with: platform
- Proposed check: rebuild the sorting step with a stock number in each row, and see if the order survives

### The dividend model fits well

Each company gets its own decision tree of unlimited depth, trained on at most a few dozen past dividends. The fit it
plots is measured on the same data. A tree without limits can memorise nearly all of that, so a high score says
nothing.

- Source: HOAIT ch. 6, examples 6-10, Example 6, published code ([record](../hoait-06-ex06-10.md))
- Helps with: platform
- Proposed check: score each company's model on dividends it has not seen

### Weights follow expected volatility

The program divides each weight by the contract multiplier. As far as I know, the platform's order function already
allows for that. If so, the Dow contract (multiplier 5) gets 2,000 times more weight for the same risk than natural
gas (10,000). With rough volatilities, about 60% of the money goes to the Dow and nearly none to energy. A comment in
the code fits this: with the intended total of 1, only a few contracts trade.

- Source: HOAIT ch. 6, examples 11-15, Example 11, published code ([record](../hoait-06-ex11-15.md))
- Helps with: platform
- Proposed check: print the final weights and compare them with one divided by volatility

### FinBERT buys on good news

The model's own file lists its labels as positive, negative, neutral. The program reads them as negative, neutral,
positive. So it buys when "neutral" scores higher than "positive". The result says nothing about news. The second
version, which is fine-tuned, uses its own order throughout but starts from a model that has another, and it is judged
on the articles it was just trained on.

- Source: HOAIT ch. 6, examples 16-19, Example 19, published code ([record](../hoait-06-ex16-19.md))
- Helps with: strategy
- Proposed check: compare the order of labels in the program with the model's own settings file

### Chronos can choose a portfolio

The notes warn that the model may have been trained on the years it is tested on. The program then picks the weights
with the best Sharpe on the forecast path. A middle forecast is very smooth, so its Sharpe is far too high and small
differences decide everything. The fine-tuned version takes three training steps, which changes almost nothing.

- Source: HOAIT ch. 6, examples 16-19, Example 18 ([record](../hoait-06-ex16-19.md))
- Helps with: strategy
- Proposed check: compare it with an equal mix of the same five stocks, on dates after the model was released

### Corrective AI improves a strategy

It did not pass in our lab. On val it took H4 from 0.12 to 0.57, but the range of the gain runs from -0.41 to 1.33. One of five
models trained on shuffled answers reached 0.58, and the simple rule "trade only when stocks move very differently from
each other" got 0.83. A small correction to our trading costs alone moved the AI's score from 0.80 to 0.57. Its features are
far fewer than the authors'. So this says our version does not work well enough, not that theirs cannot.

- Source: HOAIT ch. 8, What Is Corrective AI and Conditional Parameter Optimization ([record](../hoait-08.md))
- Helps with: strategy
- Proposed check: done as study 2 on H3 and H4, with five models trained on shuffled answers beside it

### Choosing settings each day beats fixed settings

The gold strategy goes from a Sharpe of 1.95 to 2.33 over three years. Trades last minutes and no costs are mentioned.
The features table has 400 rows for each day, which are one day's market seen 400 times. So the model has far fewer
separate examples than it seems. The published live version also uses a date before setting it, so it stops with an
error.

- Source: HOAIT ch. 8, Performance Comparisons (the same example as QT ch. 7) ([record](../hoait-08.md))
- Helps with: strategy
- Proposed check: on one of our ideas, compare it with a fixed setting, and with a random choice each day

### Asking for steps gives better analysis

The chapter judges answers by how complete and well argued they sound. It never counts errors.

- Source: HOAIT ch. 9, Prompt Engineering in Practice ([record](../hoait-09.md))
- Helps with: platform
- Proposed check: ask for 50 figures from filings whose values are known, with and without steps, and count the errors

## Proposed, not reviewed yet

Nothing yet.
