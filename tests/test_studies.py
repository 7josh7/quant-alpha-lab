import re
import numpy as np, pandas as pd
import study1, study2, study3
from alphalab import data, signals
from alphalab.registry import IDEAS, LATER_IDEAS


def test_auc_counts_new_year_prediction_in_val():
    dates = pd.to_datetime(["2015-12-29", "2015-12-30", "2015-12-31", "2016-01-04", "2016-01-05"])
    prob = np.array([np.nan, .2, .9, .3, .8])
    net = np.array([0, .01, -.01, .02, 0])
    # Dec 31 predicts the Jan 4 win. Jan 5 has no known outcome for its forecast.
    wins, scores = study2.auc_pairs(dates, net, prob, "val")
    np.testing.assert_array_equal(scores, [.9, .3])
    np.testing.assert_array_equal(wins, [True, False])
    wins, scores = study2.auc_pairs(dates, net, prob, "dev")
    np.testing.assert_array_equal(scores, [.2])
    np.testing.assert_array_equal(wins, [False])


def test_first_open_has_no_previous_close():
    report = (data.ROOT / "results/diagnose_gap.txt").read_text()
    assert "2000: 0," in report


def test_each_reported_sharpe_has_days_and_interval():
    annual = (data.ROOT / "results/profile.txt").read_text().splitlines()
    study = (data.ROOT / "results/study3.txt").read_text().splitlines()
    years = [line for line in annual if line[:4].isdigit()]
    rows = [line for line in study if re.search(r"\b(dev|val)\s+\d", line) and "[" in line]
    # H1 starts in 2008. Six stock ideas start in 2001. H7 has five settings.
    assert len(years) == 133
    assert len(rows) == 10
    score = r"-?\d+\.\d\d \[-?\d+\.\d\d, -?\d+\.\d\d\]"
    for line in years:
        assert re.fullmatch(r"\d{4}\s+H\d+\s+[1-9]\d*\s+" + score, line)
    for line in rows:
        assert re.search(r"\b(dev\s+3745|val\s+1259)\s", line)
        assert len(re.findall(score, line)) == 3
    assert max(map(len, annual + study)) <= 170


def test_only_h1_and_h7_trade_over_cash():
    ideas = {**IDEAS, **LATER_IDEAS}
    assert [name for name, idea in ideas.items() if idea.excess] == ["H1_etf_trend", "H7_calm_minus_wild"]
    prices = np.full((41, 2), 100.)
    close = prices.copy()
    close[-1] = [110, 130]
    p = data.Panel(pd.bdate_range("2015-01-01", periods=41), ["A", "B"], prices, close, prices,
                   close, np.ones_like(prices), np.full(41, .01))
    # Both stocks were liquid. Their average gain is 20%, or 19% over cash.
    np.testing.assert_allclose(signals.average_liquid(p, 2)[-1], .20)
    np.testing.assert_allclose(study3.market(p, 2)[-1], .19)
    for name, idea in ideas.items():
        long_a = idea._replace(signal=lambda p, **kw: np.tile([1., 0.], (len(p.dates), 1)))
        r = study1.simulate(p, long_a, idea.params)
        expected = .09 if name in ("H1_etf_trend", "H7_calm_minus_wild") else .10
        np.testing.assert_allclose(r.gross[-1], expected, err_msg=name)


def test_study1_describes_its_six_ideas():
    assert "six" in study1.__doc__ and "every registered idea" not in study1.__doc__
