# quant-alpha-lab

A small research lab to work through alongside *Quantitative Trading* (Chan; "QT" below) and
*Hands-On AI Trading* (Pik, Chan, Broad, Sun, Singh; "HOAIT").
Educational research on historical data. Nothing here is a recommendation to trade.

## Where it stands: no tradable alpha found yet

Six ideas and 23 settings were written down before testing (`alphalab/registry.py`). None passed.
Sharpe ratios below are annual, after costs of 5 bp one-way for stocks and 3 bp for ETFs unless marked gross.

Days count all scored trading days, including days with no trades. Brackets give a 90% confidence interval
for each Sharpe assuming independent, normally distributed daily returns. Correlated returns or heavy tails
can make these intervals misleading.

| Idea | Period | Days | Gross [90%] | Net [90%] | Why it failed |
|---|---|---:|---:|---:|---|
| H1 ETF trend, 12 months | dev | 1883 | 0.59 [-0.01, 1.19] | 0.56 [-0.04, 1.16] | Stopped working after 2015 |
| | val | 1259 | -0.12 [-0.86, 0.61] | -0.18 [-0.91, 0.56] | |
| H2 one-day stock reversal | dev | 3745 | 0.93 [0.51, 1.36] | -1.05 [-1.48, -0.62] | Breaks even at 2.4 bp |
| | val | 1259 | 0.72 [-0.02, 1.45] | -1.34 [-2.08, -0.60] | |
| H3 five-day stock reversal | dev | 3745 | 1.05 [0.62, 1.47] | 0.38 [-0.04, 0.81] | Breaks even near 8 bp in dev, less in val |
| | val | 1259 | 0.69 [-0.05, 1.43] | 0.09 [-0.65, 0.83] | |
| H4 fade opening gaps | dev | 3745 | 3.05 [2.62, 3.48] | 2.07 [1.64, 2.50] | Decay, costs and uncertain fills |
| | val | 1259 | 1.25 [0.51, 1.99] | 0.12 [-0.62, 0.86] | |
| H5 12-1 stock momentum | dev | 3745 | 0.06 [-0.37, 0.49] | 0.00 [-0.43, 0.43] | No edge in this universe |
| | val | 1259 | -0.21 [-0.94, 0.53] | -0.27 [-1.00, 0.47] | |
| H6 drift after big moves | dev | 3745 | 0.00 [-0.43, 0.43] | -0.34 [-0.77, 0.09] | No edge |
| | val | 1259 | -0.46 [-1.20, 0.28] | -0.78 [-1.51, -0.04] | |

Periods: dev = through 2015, val = 2016-2020, holdout = 2021 on. **The holdout has never been opened.**

**Corrective AI (HOAIT ch. 8) failed its test too.** Over the same 1259 val days, H4 rose from 0.12 [-0.62, 0.86]
to 0.73 [-0.00, 1.47]. The 90% interval for the gain is -0.18 to +1.45. One of five copies trained on shuffled
labels scored higher at 0.88 [0.14, 1.62]. A one-line rule also did better. Trading only when stocks were more
spread out than usual scored 0.83 [0.09, 1.56], with a gain interval of +0.25 to +1.18. H3 rose only from
0.09 [-0.65, 0.83] to 0.16 [-0.58, 0.90]. These model scores move by up to about 0.3 between scikit-learn
versions, which is itself a warning.

**The best lead is H4 plus that one-line rule**, and it is only a lead:
- The rule was chosen after seeing val, so val can no longer confirm it.
- H4 holds about 7 names a day with some 20% in the largest one.
- Its profit leans on trades filled at the day's low or high. Such trades win by construction, so this does not prove
  the data is bad, but Yahoo opening prices cannot show we would have got those fills.

## What the averages hide

[The full tables](results/profile.txt) give net Sharpe by calendar year and the side and capital figures for
both periods. Months and drawdowns span dev and val together after warm-up. A month counts if its compounded
net return is positive. Days under water count consecutive closes below the previous peak, even at the end.

| Idea | Months up | Longest under water (trading days) | Val gross long / short per year | Val capital, median / 5th percentile ($M) |
|---|---:|---:|---:|---:|
| H1 | 53.3% | 738 | 1.72% / -2.43% | — |
| H2 | 26.8% | 4,945 | 13.32% / -6.85% | 48.78 / 24.31 |
| H3 | 50.2% | 2,280 | 9.03% / -4.59% | 379.75 / 252.99 |
| H4 | 62.3% | 1,308 | -2.21% / 24.80% | 7.60 / 2.47 |
| H5 | 53.1% | 3,140 | 8.76% / -10.63% | 137.35 / 97.80 |
| H6 | 43.9% | 4,854 | 5.17% / -8.19% | 103.32 / 50.59 |

Gross contributions are daily averages times 252. H1 charges longs and credits shorts for cash after the trade.
On stock order days, capital is the amount at which any order first reaches 1% of that stock's average daily
dollar volume over the previous 20 trading days. H4 counts entries only.

## What flatters these numbers
- The stock file holds only companies in the S&P 500 in 2025. Equal-weighting them earns 17.2% a year for 2007-2020;
  the real index fund earned 10.7%. Part of that is equal weighting, much of it is hindsight.
- "Liquid" is measured at the time, but membership of the file is not.
- H4 assumes you see the opening price and still trade at it.
- The deflated-Sharpe hurdle (1.90) is harsh here because the ideas differ so much in cost. Every idea also fails a
  plain dev or val threshold, so no verdict depends on it.
- The author of the code (an AI model) knows market history after 2020. Only paper trading is truly out of sample.

### Which way does 2025 membership push each result?

We miss companies that failed, were bought or shrank out of the index. We also include smaller companies
before they grew into it, if they were liquid enough. These are judgments about the likely effect on both
sides of each trade (QT ch. 3, Example 3.3). We cannot measure it from this file.

- **H1 ETF trend — little.** Both sides trade funds. The choice of funds can still reflect hindsight.
- **H2 one-day reversal — flatters.** The biggest daily drops get the biggest long bets. Avoiding collapses
  likely saves more than shorts lose on rising future members.
- **H3 five-day reversal — flatters.** Overlapping bets can keep buying a failing firm. Skipping those losses
  likely matters more than shorting future members as they rise.
- **H4 gap reversal — either.** After a gap down, longs avoid some failing firms that keep falling. After a gap
  up, shorts can lose on future members that keep rising. Both trades end at the close.
- **H5 momentum — hurts.** Some of the past year's losers keep falling until they leave the index. Missing those
  profitable shorts likely costs more than longs gain from holding future members.
- **H6 shock drift — either.** Longs can benefit when good news lifts future members further. Shorts miss
  continued falls after bad news at companies that drop out.

## Set up and run
The environment lives in `.venv` (Python 3.12, from Anaconda). It does not touch your other environments.

    .venv\Scripts\activate                     # PowerShell; do this first in every new terminal
    python -m pytest -n 4 tests                # 88 tests, including look-ahead tests
    python study1.py                           # the six ideas
    .venv/Scripts/python.exe profile_ideas.py  # rebuild results/profile.txt
    python study2.py                           # corrective AI
    python diagnose.py ; python diagnose_gap.py
    jupyter lab                                # notebooks

In VS Code: "Python: Select Interpreter", then `.venv\Scripts\python.exe`.

To rebuild `.venv` from scratch: `C:\Users\djfre\anaconda3\python.exe -m venv .venv`, activate it, then
`pip install -r requirements.lock.txt` (exact versions used here). `requirements-deep.txt` lists the large
deep-learning packages; they are not installed. `data/` holds a ready cache, so `../LCC-QWIM` and the Fed yield file in
`../numeraxial` are needed only to rebuild it with `python -m alphalab.data`.

The books' QuantConnect examples (`from AlgorithmImports import *`) do not run in this environment. They need a free
QuantConnect account, which you create yourself.

Read in this order: `registry.py`, `backtest.py`, `signals.py`, `stats.py`, `corrective.py`.

## Work through it with the books
Start with `records/`; older notes on HOAIT are still in `BOOK_NOTES.md`. Do the exercise before moving on. Each needs a few lines of code.

| Step | Read | Look at | Exercise |
|---|---|---|---|
| 1 | QT 1-2; HOAIT 3 | `registry.py` | Write your own idea as "a change in X leads to Y because Z". Add it as H7 before running anything. |
| 2 | QT 3; HOAIT 2 (look-ahead) | `backtest.py`, `tests/` | Remove the one-day delay in `run` and see which tests catch it. Note how far H2's Sharpe jumps. |
| 3 | QT 3 (costs, sample size) | `diagnose.py` | Find the cost at which H3 breaks even in val. Compare it with your broker's real costs. |
| 4 | HOAIT 2 (sensitivity), QT 3 (snooping) | `stats.py`, `study1.py` | Test 100 random signals. Compare the best one with `luck_hurdle`. |
| 5 | QT 7 (reversion, momentum, exits) | `signals.py` | Run your H7. Record the result, pass or fail. |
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

## Next study (not started)
Test "H4 + dispersion rule" on data that can support it: official opening-auction prices, delisted companies included.
If it survives, open the holdout once with `data.open_holdout(kind, reason)`, which records every look.
