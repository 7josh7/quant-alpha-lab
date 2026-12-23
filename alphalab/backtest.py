"""Backtest engine. One rule: a decision made on day t can only be traded AFTER day t's data exist.

decision[t]  target weights (fraction of capital) chosen with data up to the close of day t.
             A row of all-NaN means "do nothing today, let positions drift".
"""
from __future__ import annotations
import dataclasses
import numpy as np
from . import looks


@dataclasses.dataclass
class Result:
    dates: object
    gross: np.ndarray      # daily return before costs
    net: np.ndarray        # after trading costs and stock-borrow fees
    turnover: np.ndarray   # sum |trades| / capital, one-way
    weights: np.ndarray    # weights held during day t
    sides: np.ndarray | None = None  # daily gross contributions, long then short
    orders: np.ndarray | None = None  # absolute weight changes, entry only for intraday trades
    traded: np.ndarray | None = None  # value traded / previous close capital
    borrow: np.ndarray | None = None  # daily stock-borrow fee / capital


def _sides(w, returns):
    long = (np.maximum(w, 0) * returns).sum(axis=-1)
    short = (np.minimum(w, 0) * returns).sum(axis=-1)
    return np.stack((long, short), axis=-1)


def legs(p):
    """Split each day into overnight (prev close -> open) and intraday (open -> close) returns."""
    prev = np.vstack([np.full((1, p.close.shape[1]), np.nan), p.close[:-1]])
    return p.open / prev - 1, p.close / p.open - 1


def close_returns(p):
    r = np.full_like(p.close, np.nan)
    r[1:] = p.close[1:] / p.close[:-1] - 1
    return r


def run(p, decision, cost_bps, borrow_bps=50.0, fill="next_open", excess=False, long_loss=None) -> Result:
    """fill='next_open': decide at close t, trade at open t+1.
    fill='next_close': decide at close t, trade at close t+1 (for the ETF file, which has closes only).
    excess=True charges longs / credits shorts the cash rate, so results are over cash.
    long_loss[t]: the share of a long position in each stock lost overnight before day t, when its company has failed."""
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
    sides = np.zeros((T, 2))
    orders = np.zeros((T, N))
    traded = np.zeros(T)
    borrow = np.zeros(T)
    gross, cost, turn, W = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros((T, N))
    for t in range(1, T):
        if fill == "next_close":
            W[t] = h
        lost = np.maximum(h, 0) @ long_loss[t] if long_loss is not None else 0.0
        r1 = h @ before[t] - lost
        sides[t] = _sides(h, before[t]) - (lost, 0.0)
        h = h * (1 + before[t]) / (1 + r1)
        target = decision[t - 1]
        if np.isfinite(target).any():
            new = np.where(tradable[t], np.nan_to_num(target), 0.0)
            orders[t] = np.abs(new - h)
            turn[t] = orders[t].sum()
            h = new
        if fill == "next_open":
            W[t] = h
        r2 = h @ after[t]
        # The second leg starts with the capital left by the first.
        cash = p.cash[t] if excess else 0.0
        sides[t] += _sides(W[t], (1 + r1) * after[t] - cash)
        h = h * (1 + after[t]) / (1 + r2)
        gross[t] = (1 + r1) * (1 + r2) - 1 - (p.cash[t] * W[t].sum() if excess else 0.0)
        traded[t] = turn[t] * (1 + r1)
        borrow[t] = np.maximum(-W[t], 0).sum() * borrow_bps / 1e4 / 252
        cost[t] = traded[t] * cost_bps / 1e4 + borrow[t]
    looks.tried(p, decision, fill)
    return Result(p.dates, gross, gross - cost, turn, W, sides, orders, traded, borrow)


def run_open_to_close(p, w_open, cost_bps) -> Result:
    """Enter at today's open, leave at today's close. w_open[t] may use today's OPEN but nothing later.
    Optimistic: it assumes you can see the opening price and still trade at it."""
    _, intraday = legs(p)
    w = np.nan_to_num(w_open)
    intraday = np.nan_to_num(intraday)
    gross = (w * intraday).sum(1)
    orders = np.abs(w)
    turn = 2 * orders.sum(1)
    traded = (orders * (2 + intraday)).sum(1)
    looks.tried(p, w_open, "open_to_close")
    return Result(p.dates, gross, gross - traded * cost_bps / 1e4, turn, w, _sides(w, intraday),
                  orders, traded, np.zeros_like(gross))
