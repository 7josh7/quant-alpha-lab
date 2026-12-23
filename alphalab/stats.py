"""How good is it, and could it be luck?"""
from __future__ import annotations
import numpy as np
from scipy import stats as st
from scipy.special import nctdtrinc

DAYS = 252


def sharpe(r):
    r = np.asarray(r); s = r.std(ddof=1)
    return float(r.mean() / s * np.sqrt(DAYS)) if len(r) > 2 and s > 0 else 0.0


def sharpe_with_interval(r):
    """Annual Sharpe and its 90% confidence interval, if estimable."""
    s, n = sharpe(r), len(r)
    if n < 3 or np.ptp(r) == 0:
        return s, None
    # For iid normal daily returns, k * sample Sharpe ~ noncentral t(n-1, k * true Sharpe).
    # Invert the 95th and 5th percentiles with k = sqrt(n/252) for annual Sharpes.
    k = np.sqrt(n / DAYS)
    lo, hi = nctdtrinc(n - 1, [.95, .05], s * k) / k
    return s, (float(lo), float(hi))


def format_sharpe(s, interval):
    if interval is None:
        return f"{s:.2f} [n/a]"
    lo, hi = interval
    return f"{s:.2f} [{lo:.2f}, {hi:.2f}]"


def sharpe_text(r):
    return format_sharpe(*sharpe_with_interval(r))


def max_drawdown(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def tstat(r, lags=10):
    """Newey-West t-statistic of the mean (allows for autocorrelated days)."""
    x = np.asarray(r) - np.mean(r); n = len(x)
    v = x @ x / n + 2 * sum((1 - k / (lags + 1)) * (x[k:] @ x[:-k]) / n for k in range(1, lags + 1))
    return float(np.mean(r) / np.sqrt(v / n)) if v > 0 else 0.0


def prob_sharpe(r, benchmark=0.0):
    """Probabilistic Sharpe ratio: chance the true annual Sharpe is above `benchmark`, given length, skew, tails."""
    r = np.asarray(r); sr = sharpe(r) / np.sqrt(DAYS); b = benchmark / np.sqrt(DAYS)
    v = 1 - st.skew(r) * sr + (st.kurtosis(r, fisher=False) - 1) / 4 * sr ** 2
    return float(st.norm.cdf((sr - b) * np.sqrt(len(r) - 1) / np.sqrt(max(v, 1e-12))))


def luck_hurdle(trial_sharpes):
    """Best annual Sharpe you would expect from this many tries if NONE of them had any skill."""
    s = np.asarray(trial_sharpes); n = len(s)
    if n < 2: return 0.0
    g = 0.5772156649
    return float(s.std(ddof=1) * ((1 - g) * st.norm.ppf(1 - 1 / n) + g * st.norm.ppf(1 - 1 / (n * np.e))))


def deflated_sharpe(r, trial_sharpes):
    """Probability that the true Sharpe beats the luck hurdle (Bailey & Lopez de Prado). Want > 0.95."""
    return prob_sharpe(r, luck_hurdle(trial_sharpes))


def summary(res, m):
    n, g = res.net[m], res.gross[m]
    traded = (res.traded if res.traded is not None else res.turnover)[m].mean()
    borrow = res.borrow[m].mean() if res.borrow is not None else 0
    net, net_90 = sharpe_with_interval(n)
    gross, gross_90 = sharpe_with_interval(g)
    return {"sharpe_gross": gross, "sharpe_gross_90": gross_90,
            "sharpe_net": net, "sharpe_net_90": net_90,
            "ann_net": float(n.mean() * DAYS),
            "ann_vol": float(n.std(ddof=1) * np.sqrt(DAYS)), "t": tstat(n), "maxdd": max_drawdown(n),
            "turnover_day": float(res.turnover[m].mean()),
            "breakeven_bps": float((g.mean() - borrow) / traded * 1e4) if traded > 0 else float("nan"),
            "days": len(n)}
