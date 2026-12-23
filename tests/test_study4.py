import numpy as np, pandas as pd
import study4
from alphalab import data, looks


def row(net, beta=0.):
    return {"sharpe_net": net, "beta": beta}


def test_marks_need_no_market_bet_and_news_that_matters_in_both_periods():
    base, every = {"dev": row(.6), "val": row(.4)}, {"dev": row(.5), "val": row(.3)}
    good = {"dev": (30., 20.), "val": (5., -5.)}
    marks = lambda *a: list(study4.own_marks(*a).values())
    assert marks(base, good) == [True, True] and marks(base, good, every) == [True, True, True]
    assert marks({**base, "val": row(.4, -.21)}, good) == [False, True]
    assert marks(base, {**good, "val": (5., 5.)}) == [True, False]
    assert marks(base, good, {**every, "val": row(.41)}) == [True, True, False]


def seven(exits):
    """Seven stocks chosen on day 0, bought at the open of day 1 for 100, held 2 days, sold at the open of day 3 at `exits`.
    Every other price is far off, so using it by mistake shows."""
    op, close = np.full((5, 7), 700.), np.full((5, 7), 900.)
    op[1], op[3] = 100, exits; close[0] = np.arange(50, 57)
    p = data.Panel(pd.bdate_range("2010-01-04", periods=5), list("ABCDEFG"), op, close, close, close, np.ones((5, 7)), np.zeros(5))
    size = np.zeros((5, 7)); size[0] = [1.5, 5, 1.5, 1.5, 5, 5, 0]
    rows = lambda *k: np.isin(np.arange(7), k) & (np.arange(5) == 0)[:, None]
    return p, size, rows(0, 1), rows(2, 3, 4, 5), rows(6)              # G stands for the average stock


def test_moves_are_compared_only_with_moves_of_similar_size():
    p, size, ours, others, average = seven([102, 110, 101, 101, 104, 104, 100])
    # Ours: +2% after a small move, +10% after a large one. Others: +1% and +4%. One small and one large of ours, so equal weights.
    got = study4.matched(p, size, ours, others, average, (1, 3), 2, np.ones(5, bool))
    np.testing.assert_allclose(got[:2], (600, 250))
    # Betting against the move turns both around.
    np.testing.assert_allclose(study4.matched(p, -size, ours, others, average, (1, 3), 2, np.ones(5, bool))[:2], (-600, -250))


def test_a_move_still_held_when_the_period_ends_is_left_out():
    p, size, ours, others, average = seven([102, 110, 101, 101, 104, 104, 100])
    assert np.isnan(study4.matched(p, size, ours, others, average, (1, 3), 2, np.arange(5) < 3)[:2]).all()
    assert np.isfinite(study4.matched(p, size, ours, others, average, (1, 3), 2, np.arange(5) < 4)[:2]).all()


def test_the_range_of_the_gain_covers_a_real_gap_and_not_a_missing_one():
    g = np.random.default_rng(0); T, N = 1500, 40
    def gain(extra):
        ours = np.zeros((T, N), bool); ours[:, :20] = True; ok = np.ones((T, N), bool)
        r = g.normal(0, .02, (T, N)); r[:, :20] += extra
        op = 100 * np.cumprod(1 + r, 0)
        p = data.Panel(pd.bdate_range("2010-01-04", periods=T), [str(i) for i in range(N)], op, op, op, op, op, np.zeros(T))
        return study4.matched(p, np.ones((T, N)), ours, ~ours, ok, (1,), 1, np.ones(T, bool))
    a, b, lo, hi = gain(.002)                                          # 20 bp a day more
    assert abs(a - b - 20) < 5 and 0 < lo < a - b < hi and hi - lo < 12
    a, b, lo, hi = gain(0.)
    assert lo < 0 < hi


def test_the_study_stops_when_more_was_tried_than_it_was_registered_with(monkeypatch):
    log = lambda script, n: [["2026-12-23", script, "stocks", f"{script}{i}"] for i in range(n)]
    def stops(rows):
        monkeypatch.setattr(looks, "rows", lambda: rows)
        try: study4.check_tries()
        except SystemExit as e: return str(e)
    assert stops(log("study1.py", 45)) is None
    assert stops(log("study1.py", 45) + log("study4.py", 10)) is None
    assert "72" in stops(log("study1.py", 46))
    assert "72" in stops(log("study1.py", 45) + log("study4.py", 11))   # changed rules run under the same name
