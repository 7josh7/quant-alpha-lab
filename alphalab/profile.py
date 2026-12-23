"""Performance and order size on the scored days of Study 1."""
import numpy as np, pandas as pd
from . import stats


def daily_capacity(p, orders):
    """Capital where the first order reaches 1% of its stock's prior dollar volume."""
    adv = pd.DataFrame(p.close * p.volume).rolling(20).mean().shift(1).to_numpy()
    limits = np.divide(.01 * adv, orders, out=np.full_like(adv, np.inf), where=orders > 0)
    daily = limits.min(axis=1)
    daily[daily == np.inf] = np.nan  # No orders.
    return daily


def capacity_percentiles(daily):
    return np.nanpercentile(daily, [50, 5])


def annual_sides(result, mask):
    return result.sides[mask].mean(axis=0) * stats.DAYS


def underwater_days(net):
    """Longest run of closes below the previous peak, starting at par."""
    equity = np.r_[1, np.cumprod(1 + net)]
    peaks = np.flatnonzero(equity == np.maximum.accumulate(equity))
    return np.diff(peaks, append=len(equity)).max() - 1


def winning_months(dates, net):
    growth = pd.Series(1 + net).groupby(dates.to_period("M")).prod()
    return (growth > 1).mean()


def yearly_sharpe(dates, net):
    return {year: (len(r), *stats.sharpe_with_interval(r)) for year, r in pd.Series(net).groupby(dates.year)}
