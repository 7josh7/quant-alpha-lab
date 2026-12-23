"""Backtest engine. One rule: a decision made on day t can only be traded AFTER day t's data exist.

decision[t]  target weights (fraction of capital) chosen with data up to the close of day t.
             A row of all-NaN means "do nothing today, let positions drift".
"""
from __future__ import annotations
import dataclasses
import numpy as np


@dataclasses.dataclass
class Result:
    dates: object
    gross: np.ndarray      # daily return before costs
    net: np.ndarray        # after trading costs and stock-borrow fees
    turnover: np.ndarray   # sum |trades| / capital, one-way
    weights: np.ndarray    # weights held during day t


def legs(p):
    """Split each day into overnight (prev close -> open) and intraday (open -> close) returns."""
    prev = np.vstack([np.full((1, p.close.shape[1]), np.nan), p.close[:-1]])
    return p.open / prev - 1, p.close / p.open - 1


def close_returns(p):
    r = np.full_like(p.close, np.nan)
    r[1:] = p.close[1:] / p.close[:-1] - 1
    return r


def run(p, decision, cost_bps, borrow_bps=50.0, fill="next_open", excess=False) -> Result:
    """fill='next_open': decide at close t, trade at open t+1.
    fill='next_close': decide at close t, trade at close t+1 (for the ETF file, which has closes only).
    excess=True charges longs / credits shorts the cash rate, so results are over cash."""
    T, N = p.close.shape
    if fill == "next_open":
        before, after = legs(p)
    elif fill == "next_close":
        before, after = close_returns(p), np.zeros((T, N))
    else:
        raise ValueError(fill)
    before, after = np.nan_to_num(before), np.nan_to_num(after)
    tradable = np.isfinite(p.open if fill == "next_open" else p.close)
    h = np.zeros(N)
    gross, cost, turn, W = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros((T, N))
    for t in range(1, T):
        r1 = h @ before[t]
        h = h * (1 + before[t]) / (1 + r1)
        target = decision[t - 1]
        if np.isfinite(target).any():
            new = np.where(tradable[t], np.nan_to_num(target), 0.0)
            turn[t] = np.abs(new - h).sum()
            h = new
        W[t] = h
        r2 = h @ after[t]
        h = h * (1 + after[t]) / (1 + r2)
        gross[t] = (1 + r1) * (1 + r2) - 1 - (p.cash[t] * W[t].sum() if excess else 0.0)
        cost[t] = turn[t] * cost_bps / 1e4 + np.maximum(-W[t], 0).sum() * borrow_bps / 1e4 / 252
    return Result(p.dates, gross, gross - cost, turn, W)


def run_open_to_close(p, w_open, cost_bps) -> Result:
    """Enter at today's open, leave at today's close. w_open[t] may use today's OPEN but nothing later.
    Optimistic: it assumes you can see the opening price and still trade at it."""
    _, intraday = legs(p)
    w = np.nan_to_num(w_open)
    gross = (w * np.nan_to_num(intraday)).sum(1)
    turn = 2 * np.abs(w).sum(1)
    return Result(p.dates, gross, gross - turn * cost_bps / 1e4, turn, w)
