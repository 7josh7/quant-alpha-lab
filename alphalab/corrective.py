"""Corrective AI: a second model decides whether to take the first strategy's bets."""
from __future__ import annotations
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from .backtest import close_returns


def features(p, primary) -> pd.DataFrame:
    """Row t uses data up to the close of day t only."""
    r = close_returns(p)
    mkt = pd.Series(np.nan_to_num(np.nanmean(r, axis=1)))
    disp = pd.Series(np.nanstd(r, axis=1)).fillna(0)
    own_var = pd.Series(np.nanmean(pd.DataFrame(r).rolling(20, min_periods=15).var().to_numpy(), axis=1))
    pnl = pd.Series(primary.net); f = {}
    for n in (1, 5, 20): f[f"mkt_ret_{n}"] = mkt.rolling(n).sum()
    f["mkt_vol_10"], f["mkt_vol_60"] = mkt.rolling(10).std(), mkt.rolling(60).std()
    f["vol_ratio"] = f["mkt_vol_10"] / f["mkt_vol_60"]
    f["disp_1"], f["disp_20"] = disp, disp.rolling(20).mean()
    f["avg_corr_20"] = mkt.rolling(20).var() / own_var
    for n in (5, 20, 60): f[f"strat_{n}"] = pnl.rolling(n).mean() / pnl.rolling(60).std()
    f["strat_turnover_5"] = pd.Series(primary.turnover).rolling(5).mean()
    f["weekday"] = pd.Series(p.dates.dayofweek.to_numpy())
    return pd.DataFrame(f)


def walk_forward(dates, X, pnl, first_year=2004, purge=5, shuffle_seed=None) -> np.ndarray:
    """P(primary makes money on day t+1), decided at the close of day t. NaN before first_year."""
    y = np.append((pnl[1:] > 0).astype(int), 0)             # label for row t is known only after day t+1
    X = X.to_numpy(); prob = np.full(len(y), np.nan); years = np.asarray(dates.year)
    for yr in range(first_year, years.max() + 1):
        test = np.flatnonzero(years == yr)
        train = np.arange(280, test[0] - 1 - purge)
        yy = y[train]
        if shuffle_seed is not None: yy = np.random.default_rng([shuffle_seed, yr]).permutation(yy)
        m = HistGradientBoostingClassifier(max_depth=3, learning_rate=.05, max_iter=100, min_samples_leaf=100,
                                           l2_regularization=1.0, random_state=0).fit(X[train], yy)
        prob[test] = m.predict_proba(X[test])[:, 1]
    return prob


def sharpe_gain_interval(a, b, reps=2000, block=20, seed=0, level=.90):
    """Block-bootstrap interval for Sharpe(a) - Sharpe(b), both measured on the same days."""
    g = np.random.default_rng(seed); n = len(a); k = n // block + 1
    idx = (g.integers(0, n, (reps, k))[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :n] % n
    sh = lambda x: x[idx].mean(1) / x[idx].std(1) * np.sqrt(252)
    return tuple(np.quantile(sh(a) - sh(b), [(1 - level) / 2, (1 + level) / 2]))
