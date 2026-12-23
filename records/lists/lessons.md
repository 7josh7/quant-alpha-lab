# Lesson

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### What leverage leaves you

The chapter says one S&P 500 E-mini futures contract is worth about $167,500 and needs about $12,000 of margin. How much
leverage is that? How far must the index fall in one day to use up the whole deposit? The same page mentions
trading firms that allow $2 million of positions on $50,000. What fall ends that account?

- Source: QT ch. 1, Scalability ([record](../qt-01.md))
- Helps with: both

### Stepping in by hand

The author says that overriding the program often makes results worse, and admits to being tempted. Suppose you skip five
of a strategy's trades this year because they felt wrong. What can its backtest still tell you about your account?

- Source: QT ch. 1, Demand on Time ([record](../qt-01.md))
- Helps with: platform

### What a Sharpe of 2 feels like

The author's rule of thumb: a strategy that wins almost every month usually has a Sharpe above 2, and one that wins almost
every day has one above 3. Turn it around. If the true Sharpe is 2, how many months in a year would you expect to lose
money? And with a Sharpe of 3, how many days out of 100?

- Source: QT ch. 2, How Does It Compare with a Benchmark ([record](../qt-02.md))
- Helps with: both

### The drawdown definition with a hole in it

The chapter defines the maximum drawdown as the fall from the highest point of the whole curve to the lowest point after
it. An account goes 100, 50, 200, 180. What does that definition report? What did the owner live through?

- Source: QT ch. 2, How Deep and Long Is the Drawdown ([record](../qt-02.md))
- Helps with: platform

### Enough variations will find something

The chapter says that if you try many variations of a basic strategy, you will probably find a very profitable one. Later
it warns about data snooping. Suppose none of your 20 variations has any edge, and you have one year of data. What Sharpe
will the best one show?

- Source: QT ch. 2, Fishing for Ideas ([record](../qt-02.md))
- Helps with: both

### Old profits

The chapter gives three reasons why the early years of a backtest look too good. H4 (fading opening gaps) has a Sharpe of
2.09 in 2001-2015 and 0.12 in 2016-2020, after costs. Which of the three could explain it, and what would you look at to
find out?

- Source: QT ch. 2, How Did the Performance Change over the Years ([record](../qt-02.md))
- Helps with: both

### What 133 good days prove

The gold pair trade is tuned on 252 days and then earns a Sharpe of about 1.5 on the next 133 days. The standard error of
a yearly Sharpe, its typical error from luck, is roughly the square root of (252 / days). If the trade had no edge at all,
how often would 133 days still show 1.5 or more? The author then tries new thresholds, sees 3.0 on the same 133 days, and
prefers them: what is that 3.0 still evidence of?

- Source: QT ch. 3, Example 3.6 ([record](../qt-03.md))
- Helps with: both

### Break-even cost from two numbers

In the Python version, one-day reversal has a Sharpe of 0.96 before costs and -2.16 after paying 5 bp per trade. Using only
these numbers, what cost would bring it to zero, and what would the Sharpe be at 2 bp? If your broker cannot get you there,
what about the strategy would have to change?

- Source: QT ch. 3, Example 3.7 ([record](../qt-03.md))
- Helps with: both

### What the cut-off test cannot see

The test deletes the last N days, reruns the program and checks that the earlier positions did not move. The gold pair
trade passes it. Yet some of its results still use information a trader would not have had. Where is it, and what other
kinds of look-ahead would pass this test?

- Source: QT ch. 3, Look-Ahead Bias ([record](../qt-03.md))
- Helps with: platform

### Which way missing companies push a result

Your price file holds only companies that survived. Idea A buys stocks that fell a lot. Idea B sells the same stocks
short. Which result looks better than it should, which looks worse, and what does that say about our H3 (reversal) and
H5 (momentum) results?

- Source: QT ch. 3, Example 3.3 ([record](../qt-03.md))
- Helps with: both

### What a month of paper trading can tell you

The chapter hopes that a month or more of paper trading may reveal data snooping, since the data are truly new. How
uncertain is a yearly Sharpe measured over 21 trading days? What, then, is paper trading good for?

- Source: QT ch. 5, Testing Your System by Paper Trading ([record](../qt-05.md))
- Helps with: both

### Three bad months

Your new strategy has a true Sharpe of 1. What is the chance that its first quarter loses money? The chapter suggests
stripping out rules and parameters to see whether the backtest collapses. When would you do that check?

- Source: QT ch. 5, Why Does Actual Performance Diverge from Expectations ([record](../qt-05.md))
- Helps with: both

### How much money the idea can carry

The chapter's rule: no order above 1% of a stock's average daily volume. H4 holds fewer than ten stocks a day, and the largest is
often above 20% of the account. How large an account do you think it could run on S&P 500 stocks?

- Source: QT ch. 5, Minimizing Transaction Costs ([record](../qt-05.md))
- Helps with: both

### How sure is a Kelly number?

The book measures a Sharpe of 0.43 and 16.9% volatility for SPY over about 15 years, and gets a leverage of 2.5. Kelly
leverage equals Sharpe divided by volatility. Using the standard error from chapter 3, what range of leverage do those 15
years really support?

- Source: QT ch. 6, Example 6.2 ([record](../qt-06.md))
- Helps with: both

### Sizing from the last six months

For strategies that hold a day or so, the chapter suggests recomputing Kelly every day from the last six months. How
uncertain is a Sharpe from 126 days? What would the leverage do from one month to the next?

- Source: QT ch. 6, Optimal Capital Allocation and Leverage ([record](../qt-06.md))
- Helps with: both

### The $100 coin

You can lose $100 or win $110 on a fair coin. The box says refusing is rational, and shows it with an account of $1,000
where the bet always stays at a tenth of your money. Is it still right to refuse if you have $5,000 and the bet stays at $100? At what
wealth does the answer change?

- Source: QT ch. 6, Box 6.1 ([record](../qt-06.md))
- Helps with: strategy

### Dev leverage, val losses

The chapter's rule: use half-Kelly, or the leverage at which the worst day so far would cost you no more than you can
bear, whichever is lower. H4's dev results give a half-Kelly of 4.7, and its worst day lost 12%. If 20% is the most you
accept in a day, what leverage do you use, and what do you expect from 2016 on?

- Source: QT ch. 6, Risk Management ([record](../qt-06.md))
- Helps with: both

### A half-life from nothing

You fit a pair on 252 days, run the book's regression and get a half-life of 22 days. The chapter calls this estimate
robust because it uses every day. What half-life would two prices that have nothing to do with each other give you?

- Source: QT ch. 7, Example 7.5 ([record](../qt-07.md))
- Helps with: both

### What does the PCA program really trade?

In the Python version, every stock's returns over the past year are fitted on five factors plus a constant, and the
fitted values are added up. Stocks are ranked on that sum. Remember that the errors of such a fit always add up to zero.
What is the ranking really based on, and what do the five factors contribute?

- Source: QT ch. 7, Example 7.4 ([record](../qt-07.md))
- Helps with: both

### One trade a year

The gasoline trade gained in 7 of its 9 years out of sample, about $2,500 a year on average, but single years ran from
-$8,000 to +$9,700. Is that enough to believe it? How many more years would you need?

- Source: QT ch. 7, Seasonal Trading Strategies ([record](../qt-07.md))
- Helps with: strategy

### Which exit fits which idea

A stock you bought because it fell keeps falling. H3 (reversal) and H5 (momentum) would each look at it again tomorrow.
What does each one tell you to do, and what does that say about adding a stop-loss to either?

- Source: QT ch. 7, What Is Your Exit Strategy ([record](../qt-07.md))
- Helps with: strategy

### Who is missing from the author's friends

The author knows many small independent traders who earn steady profits every year, and even did well while big funds lost
billions. You have met this kind of sample before, in chapter 3. Who is not in it?

- Source: QT ch. 8, Can Independent Traders Succeed ([record](../qt-08.md))
- Helps with: both

### Two Googles before 2014

Google's class C shares began trading in 2014, and the old shares changed ticker from GOOG to GOOGL. Our stock file has
prices for both names from August 2004. What is wrong with that, and what would it do to a strategy that ranks stocks?

- Source: HOAIT ch. 1, Security Identifiers ([record](../hoait-01.md))
- Helps with: platform

### Every neighbour agrees

The chapter says a strategy is likely robust when its results stay similar across many settings. Look at H4's four
settings in `results/study1.txt`, on dev and then on val. What does this test catch, and what does it miss?

- Source: HOAIT ch. 2, Parameter Sensitivity Testing ([record](../hoait-02.md))
- Helps with: both

### A 42% chance of a great strategy

QuantConnect prints a PSR against a Sharpe of 1. The chapter reads 77% as a 77% chance that the true Sharpe is above 1.
Suppose I test 29 worthless strategies on five years of data and show you only the best. What PSR would you expect to see?

- Source: HOAIT ch. 2, Parameter Sensitivity Testing ([record](../hoait-02.md))
- Helps with: both

### Predicting tomorrow's price

The first case predicts a stock's closing price for the next day. Take the simplest model there is: tomorrow's price equals
today's. For the fund IVV on dev, guess its R squared. Would you trade on it?

- Source: HOAIT ch. 3, Case Study 1 ([record](../hoait-03.md))
- Helps with: both

### 74% right on pure noise

I made price series that wander at random and asked a random forest whether each would be higher in 20 days. Split the way
the chapter shows, it was right 74% of the time. Nothing in the data can be predicted. How is that possible?

- Source: HOAIT ch. 4, Splitting of Dataset ([record](../hoait-04.md))
- Helps with: both

### The outlier rule that never fires

Ten prices sit near 100, except one of 500. The chapter flags it because its z-score is 2.84, above 2. It also
mentions a stricter limit of 3. How large would the bad price have to be to pass 3?

- Source: HOAIT ch. 4, Using Z-score to Identify Outliers ([record](../hoait-04.md))
- Helps with: platform

### Half of the spread is missing

The chapter measures the Hurst exponent of a spread that swings around zero. The tool needs positive numbers, so the program
first deletes every value that is not. It reports 0.31 and calls the pair ideal. What did it measure?

- Source: HOAIT ch. 4, Identification of Cointegrated Time Series ([record](../hoait-04.md))
- Helps with: platform

### The regime model that knew

I fitted the chapter's two-state model to the fund IVV on dev and held it only when yesterday was labelled calm. The Sharpe
rose from 0.25 to 1.16. The labels were from yesterday, so I never used today's. Would you trade it?

- Source: HOAIT ch. 5, Hidden Markov Models; also Markov Switching Dynamic Regression ([record](../hoait-05.md))
- Helps with: both

### The curve it could not continue

The example learns a wave and scores an R squared of 0.92. I kept the model and the wave, but tested on the last fifth of the
wave instead of on points picked at random. What happens to the score, and what does "forecasting" mean in the book's version?

- Source: HOAIT ch. 5, Support Vector Machines Regression with Wavelet Forecasting ([record](../hoait-05.md))
- Helps with: both

### 61% from random numbers

The inputs are random numbers, made by the program itself. The model still predicts next week's direction of SPY
correctly 61% of the time, on data it has not seen. What did it learn?

- Source: HOAIT ch. 6, examples 1-5, Example 2 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### Better than a coin, worse than a constant

The model says each day whether momentum or reversal will win, and is right 52.8% of the time. The book calls that
slightly better than guessing. Over the full history, reversal won on 14,764 of 25,588 days. What is the right thing
to compare with?

- Source: HOAIT ch. 6, examples 1-5, Example 3 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### The regime switch against doing nothing

The program holds stocks in calm markets and long bonds in wild ones. I ran it on our funds from June 2011 to 2015,
once a week. Before looking at the answer, write down what you would compare it with. Which rival would worry you
most?

- Source: HOAIT ch. 6, examples 1-5, Example 4 ([record](../hoait-06-ex01-05.md))
- Helps with: both

### Do stops help?

The book buys Coca-Cola each week with a stop-loss. 17 of 20 stop distances beat holding without one. I ran the same
rule on 406 stocks from 2000 to 2015 with a stop 5% below. For what share of them do you think the stop raised the
Sharpe?

- Source: HOAIT ch. 6, examples 6-10, Example 8 ([record](../hoait-06-ex06-10.md))
- Helps with: both

### Thirty pairs out of 1,395

The search tests 1,395 pairs of stocks, each in both directions, and keeps the better result if its p-value is below
1%. 42 pass this step, and 30 pass the rest. How many of the 42 would you expect if no pair were real?

- Source: HOAIT ch. 6, examples 6-10, Example 9 ([record](../hoait-06-ex06-10.md))
- Helps with: both

### Every setting made money

The notes for this strategy say that all combinations of settings were profitable. It buys, once a month, the stocks
that fell furthest below what the common moves explain. It is called statistical arbitrage. What does it never do, and
why does that matter?

- Source: HOAIT ch. 6, examples 11-15, Example 13; the same remark is made for Examples 11 and 15 ([record](../hoait-06-ex11-15.md))
- Helps with: both

### Saving 65 cents, risking 50 dollars

A model waits to sell 10 bitcoin until it expects a lower cost, and saves $6,888 on 366 trades. That is about $19 a
trade, on roughly $290,000. The notes say most delayed orders filled within 90 minutes. What is missing from that sum?

- Source: HOAIT ch. 6, examples 11-15, Example 12 ([record](../hoait-06-ex11-15.md))
- Helps with: both

### The answer inside the question

The input is a stock's move from open to close on days up to today. The answer is its return over the next month.
While the program runs, it measures that month from today's open. What is wrong, and would our cut-off test find it?

- Source: HOAIT ch. 6, examples 11-15, Example 15, published code ([record](../hoait-06-ex11-15.md))
- Helps with: platform

### Bad news gets worse, so buy?

The program trades on the change in a sentiment score from -10 to 10. It measures the change as (new - old) / old,
buys when that is not negative, and sells short when the score and the change are both negative. The score goes from
-2 to -4. What does it do?

- Source: HOAIT ch. 6, examples 16-19, Example 16, published code ([record](../hoait-06-ex16-19.md))
- Helps with: platform

### 99.9% accurate at what?

A network is trained on 100,000 drawn "head and shoulders" patterns and 100,000 random walks. It tells them apart
99.9% of the time on unseen examples, then trades one currency pair. What has the 99.9% shown about making money?

- Source: HOAIT ch. 6, examples 16-19, Example 17 ([record](../hoait-06-ex16-19.md))
- Helps with: both

### A delta that hardly moves

A call has 60 trading days left. With the share 20% below the strike the program says delta is 0.42, and 20% above it
says 0.58. What should the two numbers be close to, and how would you notice without knowing the formula?

- Source: HOAIT ch. 7, Generating Training Data Using Black-Scholes; published code ([record](../hoait-07.md))
- Helps with: platform

### A cost that pays you back

The program charges 1% of the change in the number of shares: 1% times (new - old). You hold 0.6 of a share and go
down to 0.5. What does it charge?

- Source: HOAIT ch. 7, Refinement with Real Data; published code ([record](../hoait-07.md))
- Helps with: platform

### Tested on its own homework

The network is tuned on Apple prices up to 17 February 2024. The test compares it with three other hedges, on one
option, from 19 December 2023 to 17 February 2024. The book says it beats them all. What is that worth?

- Source: HOAIT ch. 7, Results; published code ([record](../hoait-07.md))
- Helps with: both

### From 0.88 to 1.29

Corrective AI lifts a currency strategy's Sharpe from 0.88 to 1.29, over fifteen and a half months of new data.
Suppose the filter knew nothing and skipped days by coin toss. How often would it do at least that well?

- Source: HOAIT ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading ([record](../hoait-08.md))
- Helps with: both

### 3.5% a year before costs

The strategy sells the euro in the morning and buys it in the afternoon, every day. It earns 3.5% a year before costs,
which the book leaves out on purpose. How many times does it trade in a year, and how much may one trade cost?

- Source: HOAIT ch. 8, Applying Corrective AI to Daily Seasonal Forex Trading ([record](../hoait-08.md))
- Helps with: both

### Five tables and one winner

CPO comes first in four tables. In the fifth, five funds from 2019 to 2022, an equal mix gets 0.62 and CPO 0.42. The
book answers that nobody would have chosen the equal mix, because it did badly before. Do you accept that?

- Source: HOAIT ch. 8, Comparison with Conventional Optimization Methods; Model Tactical Asset Allocation Portfolio ([record](../hoait-08.md))
- Helps with: both

### A quarter became a year

The report says Marriott expects revenue per room to grow 4% to 5% in the first quarter of 2024. Asked about the whole
year, the model says 3% to 5% in one answer and 4% to 5% in the next two. The book calls the last answer the best one.
What does it praise, and what did it not check?

- Source: HOAIT ch. 9, Example 1 and Summarization ([record](../hoait-09.md))
- Helps with: both

### It agrees with whoever you say you are

The second prompt tells the model to be a hedge fund manager and to stress superior results and good prospects. The
answer lists no risks, although the report has a section on them. Why is that a poor way to do research?

- Source: HOAIT ch. 9, Summarization, Prompt 2 ([record](../hoait-09.md))
- Helps with: both

## Proposed, not reviewed yet

Nothing yet.
