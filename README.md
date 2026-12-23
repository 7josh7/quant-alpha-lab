# quant-alpha-lab

A small research lab to work through alongside *Quantitative Trading* (Chan; "QT" below) and
*Hands-On AI Trading* (Pik, Chan, Broad, Sun, Singh; "HOAIT").
Educational research on historical data. Nothing here is a recommendation to trade.

## Where it stands: no tradable alpha found yet

Nine ideas and 37 settings were written down before testing (`alphalab/registry.py`). None passed.
[The final review](docs/final-review.md) ranks the ideas from both books and says what comes next.
Sharpe ratios below are annual, after costs of 5 bp one-way for stocks and 3 bp for ETFs unless marked gross.
Break-even is the one-way trading cost the idea can cover after paying to borrow shares.
A negative number means it loses money even if trading is free.

Days count all scored trading days, including days with no trades. Brackets give a 90% confidence interval
for each Sharpe assuming independent, normally distributed daily returns. Correlated returns or heavy tails
can make these intervals misleading.

| Idea | Period | Days | Gross [90%] | Net [90%] | Why it failed |
|---|---|---:|---:|---:|---|
| H1 ETF trend, 12 months | dev | 1883 | 0.62 [0.01, 1.22] | 0.59 [-0.02, 1.19] | Negative net Sharpe in val |
| | val | 1259 | -0.14 [-0.88, 0.59] | -0.20 [-0.93, 0.54] | |
| H2 one-day stock reversal | dev | 3745 | 0.93 [0.51, 1.36] | -1.05 [-1.47, -0.62] | Breaks even at 2.3 bp in dev |
| | val | 1259 | 0.72 [-0.02, 1.45] | -1.34 [-2.08, -0.60] | |
| H3 five-day stock reversal | dev | 3745 | 1.05 [0.63, 1.48] | 0.39 [-0.04, 0.82] | Breaks even at 8.1 bp in dev, less in val |
| | val | 1259 | 0.69 [-0.05, 1.43] | 0.09 [-0.65, 0.83] | |
| H4 fade opening gaps | dev | 3745 | 3.08 [2.65, 3.51] | 2.09 [1.66, 2.52] | Decay, costs and uncertain fills |
| | val | 1259 | 1.25 [0.51, 1.99] | 0.12 [-0.61, 0.86] | |
| H5 12-1 stock momentum | dev | 3745 | 0.05 [-0.38, 0.48] | -0.01 [-0.44, 0.41] | No edge in this universe |
| | val | 1259 | -0.21 [-0.95, 0.52] | -0.27 [-1.01, 0.47] | |
| H6 drift after big moves | dev | 3745 | -0.03 [-0.46, 0.40] | -0.37 [-0.80, 0.06] | No edge |
| | val | 1259 | -0.46 [-1.20, 0.28] | -0.78 [-1.51, -0.04] | |
| H7 calm minus wild stocks | dev | 3745 | 0.29 [-0.13, 0.72] | 0.26 [-0.17, 0.68] | Too weak, and only the market in val |
| | val | 1259 | 0.14 [-0.60, 0.87] | 0.10 [-0.63, 0.84] | |
| H8 fade moves without news | dev | 3021 | 1.30 [0.82, 1.77] | 0.56 [0.08, 1.03] | Too weak in val; settings of 10 and 20 days make little or lose |
| | val | 1259 | 0.84 [0.10, 1.57] | 0.19 [-0.55, 0.92] | |
| H9 follow earnings-day moves | dev | 3021 | 0.76 [0.29, 1.24] | 0.23 [-0.24, 0.71] | Breaks even at 4.8 bp in val |
| | val | 1259 | 0.67 [-0.07, 1.41] | -0.02 [-0.75, 0.72] | |

Periods: dev = through 2015 (H8 and H9: from 2004), val = 2016-2020, holdout = 2021 on. **The holdout has never been opened.**

### News (study 4)

**Knowing the news helped, but neither idea passed.** We matched [each company filing](alphalab/filings.py) to its trading day and
compared moves in the same [size classes](results/study4.txt), before costs:

| Average profit per move, over the average stock | dev | val |
|---|---:|---:|
| Bet against a 5-day move without news, 5 days | +9.6 bp | +7.0 bp |
| Bet against a 5-day move with news, 5 days | +2.9 bp | +3.8 bp |
| Difference [90%] | +6.7 [+3.9, +10.0] | +3.2 [-1.3, +7.3] |
| Follow a big move on an earnings day, 40 days | +37.9 bp | +19.1 bp |
| Follow a big move on any other day, 40 days | -10.7 bp | -40.7 bp |
| Difference [90%] | +48.6 [+17.9, +76.8] | +59.8 [+19.7, +106.8] |

Earnings days differ clearly from other days in both periods. Quiet moves differ clearly from moves with news only in dev.
H8 did cover its costs in val, but its Sharpe was too low and too uncertain.

### Corrective AI (HOAIT ch. 8)

**Corrective AI failed its test.** On H3, the idea alone scored higher.
On H4, the best shuffled copy and the dispersion rule both scored higher.
The dispersion rule trades only when stock returns are more spread out than usual.
For both H3 and H4, the 90% interval for the AI's gain includes zero.

All [scores](results/study2.txt) cover the same 1259 val days. Each gain is relative to the idea traded on its own.

| Idea | Val net Sharpe [90%] | 90% interval for gain |
|---|---:|---:|
| H3 alone | 0.09 [-0.65, 0.83] | n/a |
| H3 with AI | 0.06 [-0.68, 0.79] | -0.56 to +0.50 |
| H4 alone | 0.12 [-0.61, 0.86] | n/a |
| H4 with AI | 0.57 [-0.17, 1.30] | -0.41 to +1.33 |
| H4 with the best shuffled copy (`shuffle2`) | 0.58 [-0.16, 1.31] | -0.09 to +1.03 |
| H4 with the dispersion rule | 0.83 [0.09, 1.56] | +0.25 to +1.18 |

Removing one duplicate stock out of 503 moved val net Sharpe by up to 0.56[^shuffle] for models trained on
shuffled answers, so we treat differences that size between models as noise.
These model scores move by up to about 0.3 between scikit-learn versions, which is itself a warning.

[^shuffle]: Before the cost fix, H4 `shuffle3` fell from 0.35 to -0.21 when we removed the duplicate
    in commit `80675dc`. The unrounded scores differed by 0.555.

### H4 opening gaps

**H4 with the dispersion rule is still our best lead.** We chose the rule after seeing val, so val cannot confirm it.
H4 alone concentrates its bets in a few stocks. The table shows the range of [yearly medians](results/diagnose_gap.txt).

| Period | Stocks held per day | Largest position |
|---|---:|---:|
| dev | 5 to 10 | 18% to 25% |
| val | 5 to 7 | 16% to 26% |

Much of H4's profit comes from buying at the day's low or selling short at the high.
Those trades win by construction. That alone does not prove the data is bad.
Yahoo opening prices cannot tell us whether we could have traded at those prices.

## What the averages hide

[The full tables](results/profile.txt) give net Sharpe by calendar year and the side and capital figures for
both periods. Months and drawdowns span dev and val together after warm-up. A month counts if its compounded
net return is positive. Days under water count consecutive closes below the previous peak, even at the end.

| Idea | Months up | Longest under water (trading days) | Val gross long / short per year | Val capital, median / 5th percentile ($M) |
|---|---:|---:|---:|---:|
| H1 | 53.3% | 738 | 1.65% / -2.47% | n/a |
| H2 | 26.8% | 4,945 | 13.32% / -6.85% | 48.78 / 24.31 |
| H3 | 50.2% | 2,280 | 9.03% / -4.59% | 379.75 / 252.99 |
| H4 | 63.2% | 1,308 | -2.21% / 24.80% | 7.60 / 2.47 |
| H5 | 53.1% | 3,140 | 8.76% / -10.66% | 137.68 / 98.12 |
| H6 | 43.9% | 4,854 | 5.17% / -8.19% | 103.32 / 50.59 |
| H7 | 55.6% | 1,458 | 7.99% / -6.86% | 106.55 / 75.78 |

Gross contributions are daily averages times 252. H1 and H7 charge longs and credit shorts for cash on positions held during the day.
On stock order days, capital is the amount at which any order first reaches 1% of that stock's average daily
dollar volume over the previous 20 trading days. H4 counts entries only.

## What flatters these numbers
- The stock file holds only companies in the S&P 500 in 2025. From June 2007 to December 2020, an equally weighted
  portfolio of those stocks earned 17.2% a year. The index fund earned 10.7%. Both weighting and hindsight matter.
- "Liquid" is measured at the time, but membership of the file is not.
- Before 3 April 2014, GOOG duplicates GOOGL in the stock file, so we keep only GOOGL for those dates.
- H4 assumes you see the opening price and still trade at it.
- The deflated-Sharpe hurdle is 1.92 in Study 1. That is the best Sharpe we expect from luck alone across 23 settings.
  In Study 3 it is 1.81 across 28. In Study 4 it is 2.00 for H8 and 1.97 for H9, across 71 tries.
  Trading costs vary widely across ideas. Every idea also fails a dev or val threshold, so the hurdle changes no verdict.
- The author of the code (an AI model) knows market history after 2020. Only paper trading is truly out of sample.

### Which way does 2025 membership push each result?

We miss companies that failed, were bought or shrank out of the index. We also include smaller companies
before they grew into it, if they were liquid enough. These are judgments about the likely effect on both
sides of each trade (QT ch. 3, Example 3.3). We cannot measure it from this file.

- **H1 ETF trend (little).** Both sides trade funds. The choice of funds can still reflect hindsight.
- **H2 one-day reversal (flatters).** The biggest daily drops get the biggest long bets. Avoiding collapses
  likely saves more than shorts lose on rising future members.
- **H3 five-day reversal (flatters).** Overlapping bets can keep buying a failing firm. Skipping those losses
  likely matters more than shorting future members as they rise.
- **H4 gap reversal (either).** After a gap down, longs avoid some failing firms that keep falling. After a gap
  up, shorts can lose on future members that keep rising. Both trades end at the close.
- **H5 momentum (hurts).** Some of the past year's losers keep falling until they leave the index. Missing those
  profitable shorts likely costs more than longs gain from holding future members.
- **H6 shock drift (either).** Longs can benefit when good news lifts future members further. Shorts miss
  continued falls after bad news at companies that drop out.
- **H7 calm minus wild (hurts).** Shorts miss wild companies that failed and include wild ones that later grew into
  the index.

## Set up and run
The environment lives in `.venv` (Python 3.12, from Anaconda). It does not touch your other environments.

    .venv\Scripts\activate                     # PowerShell; do this first in every new terminal
    python -m pytest -n 4 tests                # all tests, including look-ahead tests
    git config core.hooksPath .githooks        # once: run the tests and the record check before every push
    python study1.py                           # the six ideas
    .venv/Scripts/python.exe profile_ideas.py  # rebuild results/profile.txt
    python study2.py                           # corrective AI
    python study3.py                           # calm stocks against wild ones
    python -m alphalab.filings                 # company filing times from the SEC; needs the SEC_CONTACT setting
    python -m alphalab.releases                # earnings dates by company number, from the SEC's bulk file (1.6 GB)
    python study4.py                           # moves without news, and moves on earnings days
    python quantconnect/build.py               # write quantconnect/study5_paste.py, which runs on QuantConnect only
    python diagnose.py ; python diagnose_gap.py
    jupyter lab                                # notebooks

In VS Code: "Python: Select Interpreter", then `.venv\Scripts\python.exe`.

To rebuild `.venv` from scratch: `C:\Users\djfre\anaconda3\python.exe -m venv .venv`, activate it, then
`pip install -r requirements.lock.txt` (exact versions used here). `requirements-deep.txt` lists the large
deep-learning packages; they are not installed. `data/` holds a ready cache, so `../LCC-QWIM` and the Fed yield file in
`../numeraxial` are needed only to rebuild it with `python -m alphalab.data`.
`data/releases.txt` holds the time of 347,292 earnings filings by 11,971 companies through 2020, failed ones included. A joint filing
of a parent and its subsidiary counts once for each. It comes from public SEC filings and starts in July 2003, when earnings news got
its own code. To rebuild it, first save the file named at the top of `alphalab/releases.py`.
Studies read only `stocks_visible.npz` and `etfs_visible.npz`. Both end on 2020-12-31.
If you have only the full files, run `python -m alphalab.data split` once.

The books' QuantConnect examples (`from AlgorithmImports import *`) do not run in this environment. They need a free
QuantConnect account, which you create yourself.

Study 5 is registered but has not run. It asks whether H9 works on smaller stocks when companies that failed are included, so it needs
QuantConnect's prices. `quantconnect/study5_paste.py` is pasted into their web editor and run there by hand. It holds copies of the
lab's own functions, made by `build.py`, so change those and never the file. `quantconnect/rehearsal_data.py` turns our prices into the
format of their open-source engine, to rehearse the program here.

Read in this order: `registry.py`, `backtest.py`, `signals.py`, `stats.py`, `corrective.py`.

## Work through it with the books
Start with `records/`, which covers both books. Do the exercise before moving on. Each needs a few lines of code.

| Step | Read | Look at | Exercise |
|---|---|---|---|
| 1 | QT 1-2; HOAIT 3 | `registry.py` | Write your own idea as "a change in X leads to Y because Z". Add it as H10 before running anything. |
| 2 | QT 3; HOAIT 2 (look-ahead) | `backtest.py`, `tests/` | Remove the one-day delay in `run` and see which tests catch it. Note how far H2's Sharpe jumps. |
| 3 | QT 3 (costs, sample size) | `diagnose.py` | Find the cost at which H3 breaks even in val. Compare it with your broker's real costs. |
| 4 | HOAIT 2 (sensitivity), QT 3 (snooping) | `stats.py`, `study1.py` | Test 100 random signals. Compare the best one with `luck_hurdle`. |
| 5 | QT 7 (reversion, momentum, exits) | `signals.py` | Run your H10. Record the result, pass or fail. |
| 6 | QT 6 (Kelly, risk) | `stats.py` | Compute half-Kelly leverage for H3 from dev. What drawdown would val have given you? |
| 7 | HOAIT 4-5 | `corrective.py` | Replace the trees with logistic regression. If it does as well, prefer it. |
| 8 | HOAIT 6, examples 3, 4, 10, 13 | your notes | For each: what is the baseline, how many settings were tried, what is out of sample? Example 13 is long-only as coded. |
| 9 | HOAIT 8 | `study2.py` | Add one feature with a reason behind it. It must beat the dispersion rule, not just the primary. |
| 10 | QT 4-5; HOAIT 1 | - | Paper trade the survivor. HOAIT 7 (option hedging) and 9 (LLMs) are optional for this project. |

## Chapter records
What we take from the books goes into `records/`, one Markdown file per unit: `qt-01.md` to `qt-08.md`, and `hoait-01.md`
to `hoait-09.md` with chapter 6 split into `hoait-06-ex01-05.md`, `-ex06-10`, `-ex11-15` and `-ex16-19`.
Copy the layout from `records/sample/sample.md`, an invented record that shows every entry type.

    python -m alphalab.records                 # check the records and rebuild records/lists/
    python -m alphalab.records records/sample  # the same for the sample

- The agent judges its own entries, and each record says so. To overrule one, set its `Status` to `accepted` or
  `rejected`, or edit it. Rejected entries stay in the record but not in the lists.
- If anything is wrong, the command prints every problem, leaves the lists as they were and exits with an error.
- Never edit `records/lists/`; the command overwrites it. Edit the record.
- Every entry says whether it helps the platform, the strategy search or both. If it helps neither, leave it out.
- A lesson has two sides: a question for the reader, and a rule or test for the project. Either may be "Nothing needed."
- Start with `records/lists/lessons.md`: it has only the questions. The answers and the project's side are at the end of
  each record, and `lessons-project.md` collects the project's side.
- Write your own answers in `my-answers/` (create it if it is missing). Git ignores that folder, so they stay on your
  computer.

## Next studies (not started)
None of the three ideas picked in the final review passed, and nothing else is ready to test. Every idea on val makes the next
result there less convincing. Failed companies and smaller stocks are missing, and that data costs money, so the user decides. H4 with the dispersion rule waits for official opening-auction prices with delisted
companies included.

An idea that passes dev and val is first rebuilt by a second builder from its written rule. Then the user decides whether to
open the holdout with `data.open_holdout(kind, reason)`, which records every look.
