import numpy as np, pandas as pd, pytest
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


def test_moves_are_compared_only_with_moves_of_similar_size():
    """Seven stocks bought at the open of day 1 for 100 and held to the close of day 2."""
    close = np.array([[100.] * 7, [100.] * 7, [102., 110., 101., 101., 104., 104., 100.]])
    p = data.Panel(pd.bdate_range("2010-01-04", periods=3), list("ABCDEFG"), np.full((3, 7), 100.), close, close, close,
                   np.ones((3, 7)), np.zeros(3))
    size = np.zeros((3, 7)); size[0] = [1.5, 5, 1.5, 1.5, 5, 5, 0]
    ours = np.zeros((3, 7), bool); ours[0, :2] = True
    others = np.zeros((3, 7), bool); others[0, 2:6] = True
    average = np.zeros((3, 7), bool); average[0, 6] = True                     # G stands for the average stock, and earns 0
    # Ours: +2% after a small move, +10% after a large one. Others: +1% and +4%. One small and one large of ours, so equal weights.
    got = study4.matched(p, size, ours, others, average, (1, 3), 2, np.ones(3, bool))
    np.testing.assert_allclose(got, (600, 250))
    # Betting against the move turns both around.
    np.testing.assert_allclose(study4.matched(p, -size, ours, others, average, (1, 3), 2, np.ones(3, bool)), (-600, -250))


def test_the_study_stops_when_more_was_tried_than_it_was_registered_with(monkeypatch):
    tries = [["2026-12-23", s, "stocks", f"p{i}"] for i in range(45) for s in ("study1.py",)]
    monkeypatch.setattr(looks, "rows", lambda: tries + [["2026-12-23", "study4.py", "stocks", "own"]])
    study4.check_tries()
    monkeypatch.setattr(looks, "rows", lambda: tries + [["2026-12-24", "x.py (outside)", "stocks", "new"]])
    with pytest.raises(SystemExit, match="72"): study4.check_tries()
