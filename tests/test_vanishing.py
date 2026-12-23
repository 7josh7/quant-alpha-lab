"""Stocks that vanish: what the shared code does with them. Study 4's stocks all survived, so nothing here changes its result."""
import numpy as np, pandas as pd
from alphalab import data, signals as sg
from alphalab.backtest import run


def panel(open_, close, volume=None):
    open_, close = np.array(open_, float), np.array(close, float); T, N = close.shape
    return data.Panel(pd.bdate_range("2010-01-04", periods=T), [str(i) for i in range(N)], open_, close, close, close,
                      np.ones((T, N)) if volume is None else np.array(volume, float), np.zeros(T))


def test_a_range_of_ranks_leaves_out_the_most_traded():
    x = np.full((45, 5), 10.); p = panel(x, x, x * [5, 4, 3, 2, 1])
    np.testing.assert_array_equal(sg.liquid(p, (2, 3))[-1], [0, 1, 1, 0, 0])
    np.testing.assert_array_equal(sg.liquid(p, 2)[-1], [1, 1, 0, 0, 0])


def test_a_long_position_loses_more_when_its_company_failed_and_a_short_gains_nothing():
    """Half long A, half short B, bought at 100. Neither has a price after day 1. On day 2 the long loses 55% of its half."""
    nan = np.nan; x = [[100, 100], [100, 100], [nan, nan], [nan, nan]]; p = panel(x, x)
    want = np.full((4, 2), nan); want[0] = [.5, -.5]
    loss = np.zeros((4, 2)); loss[2] = .55
    r = run(p, want, 0, 0, long_loss=loss)
    np.testing.assert_allclose(r.gross, [0, 0, -.275, 0])
    np.testing.assert_allclose(r.sides.sum(1), r.gross)
    np.testing.assert_allclose(run(p, want, 0, 0).gross, 0)


def test_the_events_of_a_vanished_stock_stop_counting():
    """Two events of 2% each, held 3 days. Stock 0 has no price from day 2, so its share of the hedge goes too."""
    e, ok = np.zeros((4, 4)), np.ones((4, 4), bool); e[0, :2] = 1; ok[2:, 0] = False
    alive = np.ones((4, 4), bool); alive[2:, 0] = False
    w = sg._follow(e, ok, 3, alive)
    np.testing.assert_allclose(w[1], [.01, .01, -.01, -.01])           # 4% bought, so 1% sold of each of the 4
    np.testing.assert_allclose(w[2], [0, .02 - .02 / 3, -.02 / 3, -.02 / 3])


def test_a_vanished_stock_gives_its_rank_to_the_next_one():
    """Ten stocks trade 10, 9, ... 1 a day. When the largest ends, the next five fill the five ranks the same day."""
    close = np.ones((70, 10)); close[65:, 0] = np.nan
    p = data.Panel(pd.bdate_range("2010-01-04", periods=70), list(range(10)), *[close] * 4, np.tile(np.arange(10., 0, -1), (70, 1)), np.zeros(70))
    np.testing.assert_array_equal(np.flatnonzero(sg.liquid(p, 5)[64]), [0, 1, 2, 3, 4])
    np.testing.assert_array_equal(np.flatnonzero(sg.liquid(p, 5)[65]), [1, 2, 3, 4, 5])
