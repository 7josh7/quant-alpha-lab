import numpy as np, pandas as pd
from alphalab import signals as sg, stats
from test_lab import fake


def filed(p, *rows):
    """Made-up filings at noon: (stock, row of the day, is it earnings). Every stock but S39 also files on day 0."""
    rows = [(f"S{i}", 0, False) for i in range(39)] + list(rows)
    return pd.DataFrame({"name": [r[0] for r in rows], "time": [p.dates[r[1]] + pd.Timedelta(hours=12) for r in rows],
                         "earnings": [r[2] for r in rows]})


def test_quiet_reversal_leaves_a_stock_alone_for_five_days_after_news():
    p = fake(T=200); t = filed(p, ("S3", 150, False), ("S4", 150, False))    # two, so one can be bought and one sold
    quiet, news, every = (sg.quiet_reversal(p, moves=m, table=t)[:, 3] for m in ("quiet", "news", "all"))
    # Five slices are held. From day 154 all five were chosen with the filing in view; on day 155 one was not.
    assert quiet[149] != 0 and quiet[153] != 0 and quiet[154] == 0 and quiet[155] != 0
    assert news[149] == 0 and news[158] != 0 and news[159] == 0
    assert (every[150:160] != 0).all()


def test_quiet_reversal_never_trades_a_stock_whose_filings_we_cannot_see():
    p = fake(T=200)
    for m in ("quiet", "news", "all"):
        assert (sg.quiet_reversal(p, moves=m, table=filed(p))[:, 39] == 0).all()


def jump(day, size):
    """Forty stocks with ordinary moves of about 1.3% a day, except that S3 moves by `size` on `day`."""
    p = fake(T=200); p.close[day:, 3] *= 1 + size
    return p


def test_earnings_drift_follows_the_move_for_the_days_it_should():
    for size, side in ((.10, 1), (-.10, -1)):
        p = jump(150, size)
        w = sg.earnings_drift(p, hold=3, min_move=5, table=filed(p, ("S3", 150, True)))
        # 2% on the event, and the 40 stocks share the hedge: 0.02 / 40 = 0.0005 each.
        np.testing.assert_allclose(w[150:153, 3], side * .0195)
        np.testing.assert_allclose(w[150:153, 4], side * -.0005)
        assert (w[149] == 0).all() and (w[153] == 0).all()


def test_earnings_drift_tells_earnings_from_other_big_moves():
    p = jump(150, .10); earn, none = filed(p, ("S3", 150, True)), filed(p, ("S3", 150, False))
    assert (sg.earnings_drift(p, table=none) == 0).all()
    assert (sg.earnings_drift(p, moves="other", min_move=5, table=earn) == 0).all()
    np.testing.assert_allclose(sg.earnings_drift(p, hold=3, moves="other", min_move=5, table=none)[150, 3], .0195)


def test_luck_hurdle_counts_tries_beyond_the_listed_ones():
    # The best of 100 draws from a normal curve with spread 1 is 2.51 on average.
    trials = [-.5 ** .5, .5 ** .5]
    assert abs(stats.luck_hurdle(trials, tries=100) - 2.51) < .03
    r = np.random.default_rng(0).normal(.001, .01, 1000)
    assert stats.deflated_sharpe(r, trials, tries=100) < stats.deflated_sharpe(r, trials)


def test_cutting_the_data_changes_no_earlier_decision():
    p = fake(T=300); g = np.random.default_rng(1)
    t = filed(p, *[(f"S{g.integers(39)}", int(g.integers(1, 300)), bool(g.integers(2))) for _ in range(300)])
    for f, modes in ((sg.quiet_reversal, ("quiet", "news", "all")), (sg.earnings_drift, ("earnings", "other"))):
        for m in modes:
            full = f(p, moves=m, table=t)
            for n in (199, 200, 299):
                assert np.abs(full[n - 1]).sum() > 0
                np.testing.assert_allclose(f(p.head(n), moves=m, table=t), full[:n], atol=1e-12)
