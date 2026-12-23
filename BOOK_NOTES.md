# Notes on the two books

My summary, in my own words. Read: all of QT; HOAIT preface, introduction and chapters 1-4, 7 and 9 in full, 8 up to its
closing pages, 5 up to its ranking example, and 6 through part of example 8. For HOAIT examples 8-19 I read the published
code and its notes, not the book's text.

## Quantitative Trading, 2nd ed. (Chan): the ideas to keep
- Prefer simple strategies in niches too small for large funds.
- Costs decide most outcomes. He uses about 5 bp one-way for S&P 500 stocks and 1 bp for E-mini futures.
- Four ways to fool yourself: survivorship bias, look-ahead, data snooping, ignored costs.
- Look-ahead test: cut off the last N days, rerun, and compare the positions. (`tests/test_lab.py` does this.)
- Keep to about five parameters. For 95% confidence that the true Sharpe is at least 0, a backtest Sharpe of 1 needs
  681 daily points, and a Sharpe of 2 needs 174.
- Sizing: Kelly leverage is mean / variance. Use half of it or less, capped by the drawdown you can bear.
- Mean reversion and momentum need different exits. Cointegration is not correlation. For a mean-reverting spread,
  the half-life suggests the holding period.
- Watch for: the natural-gas seasonal is described as profitable 14 years running, but its own table shows losses in
  2009, 2010, 2012 and 2015; and the GLD/GDX 1 and 0.5 thresholds were picked using the test set.

## Hands-On AI Trading: how to use it
- The introduction says example settings were chosen to illustrate performance. Treat results as demonstrations.
- **Ch. 2 is the most useful early chapter**: remove, replace or reduce parameters; test sensitivity; use out-of-sample
  data only two or three times; start from cause and effect. It lists an LLM used on dates before its release as look-ahead.
- Ch. 4-5 are a tour of tools on synthetic data. Two cautions: `train_test_split` shuffles by default, which leaks
  the future in time series, and its Hurst example drops all non-positive spread values before measuring.
- Ch. 8 has the best AI idea: predict whether *your own strategy* will win, not the market. Its evidence is limited.
  The FX example leaves out costs (Sharpe 0.88 to 1.29), and in the five-ETF test equal weighting beat the
  authors' method out of sample (0.62 against 0.42).
- Ch. 9 is about LLMs as research assistants, not trading signals.

## Chapter 6 examples worth critiquing
| Example | Question to ask |
|---|---|
| 2 Preprocessing | The factors are random numbers, yet accuracy is 0.61. Why? (SPY rises most weeks.) |
| 3 Momentum vs reversion | Out-of-sample accuracy is 52.8%. What would always guessing the common class give? |
| 4 Markov regimes | Sharpe swings with the lookback, and one year gives a negative Sharpe. Is that robust? |
| 5 FX wavelet SVM | 20x leverage and unstable results. What survives at 1x? |
| 9 Pair selection | 1,395 pairs tested, 30 found. How many would chance give? |
| 10 Stock ranking | Sharpe drops from 0.45 to 0.09 when one more component is added. |
| 13 PCA stat arb | Called mean reversion, but the code only ever goes long. |

## Problems in the published code
- 21 of 71 `.py` files (chapters 4 and 5) do not parse, because of typographic dashes, spaces and quotes.
- Ch. 7: the Black-Scholes delta omits the division by sigma times root-t in d1, and mixes daily volatility with
  time in years.
- Example 19: the fine-tuned FinBERT scores the same articles it was trained on.
- Example 3: predictions appear to be matched to the wrong dates, and the scaler is fitted on the whole sample.
- Ch. 8: the live-mode dates in the parameter-optimization example use `end_date` before it is set.
