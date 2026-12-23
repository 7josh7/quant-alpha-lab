"""The ideas. Each function turns a Panel into decision weights. Gross exposure is about 1; H1-H6 are about half long,
half short, H7 holds more of its calm side so that both sides carry the same market risk."""
from __future__ import annotations
import numpy as np, pandas as pd
from pandas.tseries.holiday import (AbstractHolidayCalendar, Holiday, nearest_workday, sunday_to_monday,
                                    USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
                                    USLaborDay, USThanksgivingDay)
from . import filings
from .backtest import close_returns


class NYSE(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


NYSE_DAYS = pd.offsets.CustomBusinessDay(calendar=NYSE()).calendar


def _roll(x, n, f, minp=None):
    return getattr(pd.DataFrame(x).rolling(n, min_periods=minp or n), f)().to_numpy()

def _lag(x, n=1):
    y = np.full_like(x, np.nan, dtype=float); y[n:] = x[:-n]; return y

def _unit(w):
    """Dollar-neutral, gross 1."""
    w = w - np.nanmean(w, axis=1, keepdims=True)
    g = np.nansum(np.abs(w), axis=1, keepdims=True)
    return np.nan_to_num(np.divide(w, g, out=np.zeros_like(w), where=g > 0))

def _month_end(dates):
    """Last scheduled NYSE session, known without the next row."""
    days = dates.to_numpy(dtype="datetime64[D]")
    nxt = days.astype("datetime64[M]") + np.timedelta64(1, "M")
    return days == np.busday_offset(nxt, -1, roll="forward", busdaycal=NYSE_DAYS)

def _only_on(w, days):
    w = w.copy(); w[~days] = np.nan; return w

def liquid(p, n):
    """The n names with the highest trailing 60-day median dollar volume, known at the close of day t. For n = (301, 1300), the
    names with those ranks. Only names with a close that day are ranked."""
    first, last = n if isinstance(n, tuple) else (1, n)
    dv = _roll(p.close * p.volume, 60, "median", 40).copy(order="K"); dv[~np.isfinite(p.close)] = np.nan
    rank = pd.DataFrame(-dv).rank(axis=1).to_numpy()
    return np.ascontiguousarray((first <= rank) & (rank <= last))      # a fixed memory order keeps the last digit of later sums


def etf_trend(p, lookback=252, vol_days=60):
    """H1. Own-asset trend: long if the fund beat cash over `lookback` days, short if not; equal risk; monthly."""
    r = close_returns(p) - p.cash[:, None]
    s = np.sign(_roll(np.log1p(r), lookback, "sum"))
    w = s * 0.10 / (_roll(r, vol_days, "std") * np.sqrt(252)) / p.close.shape[1]
    return _only_on(w, _month_end(p.dates))

def reversal_1d(p, universe=300):
    """H2. Khandani-Lo: buy yesterday's losers, sell yesterday's winners; daily."""
    r = np.where(liquid(p, universe), close_returns(p), np.nan)
    return _unit(-r)

def reversal_multi(p, lookback=5, universe=300):
    """H3. Slower reversal in volatility units, held in `lookback` overlapping slices to cut turnover."""
    ok = liquid(p, universe)
    return _fade(p, lookback, ok, ok)

def stretch(p, lookback, ok):
    """How far each stock moved in `lookback` days against the average of the `ok` stocks, in usual moves of that length."""
    r = close_returns(p)
    r = r - np.nanmean(np.where(ok, r, np.nan), axis=1, keepdims=True)
    return _roll(r, lookback, "sum") / (_roll(r, 60, "std", 40) * np.sqrt(lookback))

def _fade(p, lookback, ok, trade):
    """Fade each move against the average of the `ok` stocks, but only in the `trade` ones."""
    w = _unit(np.where(trade, -np.clip(stretch(p, lookback, ok), -3, 3), np.nan))
    return _roll(w, lookback, "mean", 1)

def gap_reversal(p, threshold=1.0, universe=300):
    """H4. Fade unusual opening gaps: enter at the open, leave at the close.
    Row t uses today's OPEN and otherwise only data up to yesterday."""
    r = close_returns(p); prev = _lag(p.close)
    gap = p.open / prev - 1
    gap = np.where(_lag(liquid(p, universe).astype(float)) == 1, gap, np.nan)
    z = (gap - np.nanmean(gap, axis=1, keepdims=True)) / _lag(_roll(r, 60, "std", 40))
    w = np.where(np.abs(z) >= threshold, -np.clip(z, -4, 4), 0.0)
    long, short = np.maximum(w, 0), np.maximum(-w, 0)
    L, S = np.nansum(long, 1, keepdims=True), np.nansum(short, 1, keepdims=True)
    ok = (L > 0) & (S > 0)
    return np.where(ok, np.nan_to_num(0.5 * long / np.where(ok, L, 1) - 0.5 * short / np.where(ok, S, 1)), 0.0)

def momentum_xs(p, lookback=252, skip=21, universe=300):
    """H5. Classic 12-1 momentum across stocks, by rank; monthly."""
    past = np.where(liquid(p, universe), _lag(p.close, skip) / _lag(p.close, lookback) - 1, np.nan)
    return _only_on(_unit(pd.DataFrame(past).rank(axis=1, pct=True).to_numpy()), _month_end(p.dates))

def shock_drift(p, sigmas=3.0, hold=20, volume_mult=2.0, universe=300):
    """H6. Stand-in for post-earnings drift: after a big move on heavy volume, follow it for `hold` days."""
    ok = liquid(p, universe); r = close_returns(p)
    r = r - np.nanmean(np.where(ok, r, np.nan), axis=1, keepdims=True)
    z = r / _lag(_roll(r, 60, "std", 40))
    heavy = p.volume > volume_mult * _lag(_roll(p.volume, 60, "median", 40))
    e = np.where(ok & heavy & (np.abs(z) >= sigmas), np.sign(z), 0.0)
    return _follow(e, ok, hold, np.isfinite(p.close))

def _follow(e, ok, hold, alive):
    """Hold 2% per event for `hold` days, hedge the net with all `ok` stocks, and never exceed gross 1. The events of a stock
    without a price that day, one that is not `alive`, do not count."""
    held = _roll(e, hold, "sum", 1).copy(order="K"); held[~alive] = 0      # same memory order, so sums round as they always did
    w = held / 50.0                                   # 2% per event
    w = w - np.where(ok, w.sum(1, keepdims=True) / np.maximum(ok.sum(1, keepdims=True), 1), 0)   # hedge the net
    g = np.abs(w).sum(1, keepdims=True)
    return w / np.maximum(g, 1.0)

def _events(p, table):
    return filings.events(p, filings.load() if table is None else table)

def quiet_reversal(p, lookback=5, universe=300, moves="quiet", table=None):
    """H8. H3, but only where the company filed no news during the move. For comparison, moves="all" fades every move.
    Stocks whose filings we cannot see are never traded."""
    ok = liquid(p, universe); e = _events(p, table)
    return _fade(p, lookback, ok, ok & e.visible & {"quiet": ~recent_news(e, lookback), "all": True}[moves])

def recent_news(e, days):
    return _roll(e.news.astype(float), days, "max", 1) == 1

def surprise(p, universe=300):
    """Today's move against the average liquid stock, in usual days of the 60 before it."""
    r = close_returns(p) - average_liquid(p, universe)[:, None]
    return r / _lag(_roll(r, 60, "std", 40))

def earnings_drift(p, hold=40, min_move=1.0, universe=300, table=None):
    """H9. When a stock moves at least `min_move` usual days on its earnings day, follow it for `hold` days."""
    ok = liquid(p, universe); e = _events(p, table); z = surprise(p, universe)
    return _follow(np.where(ok & e.visible & e.earnings & (np.abs(z) >= min_move), np.sign(z), 0.0), ok, hold,
                   np.isfinite(p.close))

def average_liquid(p, n, returns=None):
    """Mean return of the stocks that `liquid(p, n)` picked at yesterday's close."""
    was_liquid = _lag(liquid(p, n).astype(float)) == 1
    r = close_returns(p) if returns is None else returns
    return np.nanmean(np.where(was_liquid, r, np.nan), axis=1)

def trailing_beta(p, lookback=252, universe=300):
    """Each stock's beta to the average liquid stock, over the last `lookback` days (at least 80% of them present)."""
    r = close_returns(p)
    m = average_liquid(p, universe, r)[:, None]
    both = np.isfinite(r) & np.isfinite(m)
    x, y = np.where(both, m, np.nan), np.where(both, r, np.nan)
    mean = lambda z: _roll(z, lookback, "mean", int(.8 * lookback))
    var = mean(x * x) - mean(x) ** 2
    return np.divide(mean(x * y) - mean(x) * mean(y), var, out=np.full_like(r, np.nan), where=var > 1e-12)

def calm_minus_wild(p, lookback=252, universe=300):
    """H7. Long the low-beta half, short the high-beta half, by rank; each side sized to the same beta; monthly."""
    beta = np.where(liquid(p, universe), trailing_beta(p, lookback, universe), np.nan)
    rank = pd.DataFrame(beta).rank(axis=1).to_numpy()
    k = np.nan_to_num(rank - np.nanmean(rank, axis=1, keepdims=True))
    side = lambda s: np.divide(s, s.sum(1, keepdims=True), out=np.zeros_like(s), where=s.sum(1, keepdims=True) > 0)
    long, short = side(np.maximum(-k, 0)), side(np.maximum(k, 0))
    risk = lambda s: np.nansum(s * beta, axis=1, keepdims=True)
    a, b = risk(long), risk(short)
    w = np.divide(b * long - a * short, a + b, out=np.zeros_like(beta), where=(a > 0) & (b > 0))
    return _only_on(w, _month_end(p.dates))
