"""Run:  python -m unittest discover -s tests -v"""
import json, pathlib, sys, tempfile, unittest
from unittest.mock import patch
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from alphalab import backtest as bt, corrective as ca, data, signals as sg, stats
from alphalab.registry import IDEAS, LATER_IDEAS, registry

EVERY_IDEA = {**IDEAS, **LATER_IDEAS}


def fake(T=700, N=40, seed=0):
    g = np.random.default_rng(seed)
    d = pd.bdate_range("2010-01-04", periods=T)
    on, idy = g.normal(0, .006, (T, N)), g.normal(0, .012, (T, N))
    close = 50 * np.exp(np.cumsum(on + idy, 0)); op = close * np.exp(-idy)
    hi, lo = np.maximum(op, close) * 1.003, np.minimum(op, close) * .997
    return data.Panel(d, [f"S{i}" for i in range(N)], op, hi, lo, close, g.lognormal(14, .6, (T, N)), np.full(T, 1e-4))


class Registry(unittest.TestCase):
    def test_study_saves_the_judgment_for_each_idea(self):
        report = pathlib.Path(__file__).resolve().parents[1] / "results" / "study1.json"
        bias = json.loads(report.read_text())["membership_bias"]
        for name, idea in IDEAS.items():
            self.assertEqual(bias[name], {"direction": idea.direction, "reason": idea.reason})

    def test_study_shows_the_judgment_with_each_result(self):
        table = pathlib.Path(__file__).resolve().parents[1] / "results" / "study1.txt"
        lines = table.read_text().splitlines()
        for name, idea in IDEAS.items():
            val = next(i for i, line in enumerate(lines) if line.split()[:2] == [name, "val"])
            self.assertIn(idea.direction, lines[val + 1], name)
            self.assertIn(idea.reason, lines[val + 1], name)

    def test_new_entries_cannot_bypass_registration(self):
        ideas = registry({})
        with self.assertRaises(TypeError):
            ideas["H7"] = ()

    def test_registration_requires_one_line_of_reasoning(self):
        for reason in (None, "   ", "one\ntwo", "one\n"):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, "H7.*reason"):
                registry({"H7": IDEAS["H1_etf_trend"]._replace(reason=reason)})

    def test_registration_rejects_an_unknown_direction(self):
        with self.assertRaisesRegex(ValueError, "H7.*direction"):
            registry({"H7": IDEAS["H1_etf_trend"]._replace(direction="unknown")})

    def test_registration_rejects_an_old_entry_without_a_judgment(self):
        with self.assertRaisesRegex(ValueError, "H7.*direction.*reason"):
            registry({"H7": IDEAS["H1_etf_trend"][:-2]})

    def test_every_idea_explains_membership_bias(self):
        for name, idea in IDEAS.items():
            self.assertIn(idea.direction, ("flatters", "hurts", "either", "little"), name)
            self.assertTrue(idea.reason.strip(), name)
            self.assertEqual(len(idea.reason.splitlines()), 1, name)


class LookAhead(unittest.TestCase):
    """Past decisions must survive cutting the future or rescaling one name."""
    def test_month_ends_even_when_data_stop_today(self):
        for day in ("2002-03-28", "2004-05-28", "2010-05-28", "2010-12-31",
                    "2013-03-28", "2018-03-29", "2019-01-31", "2020-02-28"):
            with self.subTest(day=day):
                p = fake(65, 2)
                p.dates = pd.bdate_range(end=day, periods=65)
                w = sg.etf_trend(p, lookback=20)
                self.assertTrue(np.isnan(w[-2]).all())
                self.assertTrue(np.isfinite(w[-1]).all())

    def assert_truncation(self, f, **kw):
        p = fake()
        full = f(p, **kw)
        active = np.flatnonzero(np.nansum(np.abs(full[1:-2]), axis=1) > 0) + 1
        self.assertTrue(active.size, f"{f.__name__} never trades")
        cuts = {100, 150, 400, 401, 555, 699}
        for t in active[[0, len(active) // 2, -1]]:
            cuts.update((t, t + 1, t + 2))
        for n in sorted(cuts):
            np.testing.assert_allclose(f(p.head(n), **kw), full[:n], atol=1e-12, err_msg=f"{f.__name__} at {n}")

    def test_truncation(self):
        for idea in EVERY_IDEA.values():
            self.assert_truncation(idea.signal, **idea.params)

    def test_truncation_catches_trading_during_fit(self):
        def cheat(p):
            year = p.close[:252]
            return (p.close - year.mean(axis=0)) / year.std(axis=0)

        with self.assertRaises(AssertionError):
            self.assert_truncation(cheat)

    def test_truncation_catches_tomorrows_sign_at_month_end(self):
        def cheat(p):
            change = np.diff(p.close, axis=0, append=p.close[-1:])
            return sg.calm_minus_wild(p) * np.sign(change)

        with self.assertRaisesRegex(AssertionError, "cheat at"):
            self.assert_truncation(cheat)

    def assert_scale_invariant(self, f, **kw):
        p, q = fake(seed=2), fake(seed=2)  # Every idea trades S0 with this seed.
        weights = f(p, **kw)
        self.assertTrue((np.abs(weights[:-1, 0]) > 0).any(), f"{f.__name__} never trades S0")
        for prices in (q.open, q.high, q.low, q.close):
            prices[:, 0] *= 2
        q.volume[:, 0] /= 2
        np.testing.assert_allclose(f(q, **kw), weights, atol=1e-12, err_msg=f"{f.__name__} changed after scaling S0")

    def test_scaling_one_name(self):
        for idea in EVERY_IDEA.values():
            self.assert_scale_invariant(idea.signal, **idea.params)

    def test_scaling_catches_a_price_filter(self):
        def under_50(p):
            return (p.close < 50).astype(float)

        with self.assertRaisesRegex(AssertionError, "changed after scaling S0"):
            self.assert_scale_invariant(under_50)

    def test_gap_signal_sees_only_the_open(self):
        p, q = fake(), fake(); t = 500
        for f in ("high", "low", "close", "volume"):
            getattr(q, f)[t:] *= np.random.default_rng(1).uniform(.5, 2, getattr(q, f)[t:].shape)
        np.testing.assert_allclose(sg.gap_reversal(p)[:t + 1], sg.gap_reversal(q)[:t + 1], atol=1e-12)

    def test_truncation_test_can_fail(self):
        p = fake(); cheat = lambda q: np.vstack([q.close[1:], q.close[-1:]])
        self.assertFalse(np.allclose(cheat(p.head(400)), cheat(p)[:400]))


class CalmMinusWild(unittest.TestCase):
    def test_small_and_nonpositive_side_betas(self):
        # Only the last return is nonzero. The two stocks average +20% that day.
        p = fake(65, 2)
        p.dates = pd.bdate_range(end="2019-01-31", periods=65)
        p.close[:] = 100
        for prices, weights in [([101, 139], [.975, -.025]),  # betas .05 and 1.95
                                ([100, 140], [0, 0]),        # 0 and 2
                                ([80, 160], [0, 0])]:        # -1 and 3
            with self.subTest(prices=prices):
                p.close[-1] = prices
                np.testing.assert_allclose(sg.calm_minus_wild(p, lookback=10)[-1], weights)

    def market(self, premium=0.0):
        """60 stocks whose true betas run from 0.4 to 1.6; `premium` is extra daily return per unit of calm."""
        p = fake(1500, 60, 5); g = np.random.default_rng(6); beta = np.linspace(.4, 1.6, 60)
        r = beta * g.normal(0, .01, (1500, 1)) + g.normal(0, .01, (1500, 60)) + premium * (1 - beta)
        p.close = 50 * np.exp(np.cumsum(r, 0)); p.open = np.vstack([p.close[:1], p.close[:-1]])
        p.high, p.low = np.maximum(p.open, p.close), np.minimum(p.open, p.close)
        return p, beta

    def test_recovers_known_betas(self):
        p, beta = self.market()
        np.testing.assert_allclose(sg.trailing_beta(p, 1200)[-1], beta, atol=.1)

    def test_sides_carry_the_same_beta_and_add_to_one(self):
        p, beta = self.market(); w = sg.calm_minus_wild(p); w = w[np.isfinite(w).any(1)][-1]
        self.assertAlmostEqual(np.abs(w).sum(), 1, places=9)
        self.assertLess(abs(w @ beta), .05)
        self.assertGreater(w[:20].min(), 0); self.assertLess(w[-20:].max(), 0)

    def test_finds_a_planted_calm_premium(self):
        run = lambda premium: stats.sharpe(bt.run(p := self.market(premium)[0], sg.calm_minus_wild(p), 0, 0).gross[300:])
        self.assertGreater(run(.001), run(0) + 1)


class CorrectiveAI(unittest.TestCase):
    def setUp(self):
        self.p = fake(1500, 30); self.base = lambda q: bt.run(q, sg.reversal_1d(q), 5)

    def test_features_and_probabilities_ignore_the_future(self):
        p, n = self.p, 1200; q = p.head(n); a, b = self.base(p), self.base(q)
        X, Y = ca.features(p, a), ca.features(q, b)
        np.testing.assert_allclose(X.iloc[:n], Y, atol=1e-9)
        np.testing.assert_allclose(ca.walk_forward(p.dates, X, a.net, 2013)[:n], ca.walk_forward(q.dates, Y, b.net, 2013), atol=1e-9)

    def test_learns_a_planted_regime_but_not_noise(self):
        T = len(self.p.dates); g = np.random.default_rng(0); x = g.normal(size=T)
        for strength in (2.0, 0.0):                         # best possible hit rate is 1/2 + atan(strength)/pi
            best = .5 + np.arctan(strength) / np.pi
            pnl = np.append(0, strength * x[:-1]) + g.normal(size=T)
            prob = ca.walk_forward(self.p.dates, pd.DataFrame({"x": x}), pnl, 2013); m = np.isfinite(prob); m[-1] = False
            hit = ((prob > .5) == np.append(pnl[1:] > 0, False))[m].mean()
            self.assertAlmostEqual(hit, best, delta=.06, msg=f"strength {strength}")


class Engine(unittest.TestCase):
    def test_hand_worked_next_open(self):
        d = pd.bdate_range("2020-01-01", periods=4); c = np.array([[100.], [110], [121], [121]]); o = np.array([[100.], [100], [110], [121]])
        p = data.Panel(d, ["A"], o, np.maximum(o, c), np.minimum(o, c), c, c * 0 + 1, np.zeros(4))
        dec = np.array([[1.], [np.nan], [0], [np.nan]])
        r = bt.run(p, dec, cost_bps=10)
        np.testing.assert_allclose(r.gross, [0, .10, .10, 0], atol=1e-12)        # buy 100 open d1, sell 121 open d3
        np.testing.assert_allclose(r.turnover, [0, 1, 0, 1], atol=1e-12)
        self.assertAlmostEqual((r.gross - r.net).sum(), 2 * 10 / 1e4)

    def test_next_close_waits_a_day(self):
        d = pd.bdate_range("2020-01-01", periods=4); c = np.array([[100.], [200], [220], [220]])
        p = data.Panel(d, ["A"], c, c, c, c, c, np.zeros(4))
        r = bt.run(p, np.array([[1.], [np.nan], [np.nan], [np.nan]]), 0, fill="next_close")
        np.testing.assert_allclose(r.gross, [0, 0, .10, 0], atol=1e-12)          # misses the 100% jump on day 1

    def test_drift_needs_no_trades_for_buy_and_hold(self):
        p = fake(); dec = np.full(p.close.shape, np.nan); dec[0] = 1 / p.close.shape[1]
        self.assertAlmostEqual(bt.run(p, dec, 5).turnover.sum(), 1.0)

    def test_buy_and_hold_matches_prices(self):
        p = fake(N=1); dec = np.full(p.close.shape, np.nan); dec[0] = 1
        self.assertAlmostEqual(np.prod(1 + bt.run(p, dec, 0).gross), p.close[-1, 0] / p.open[1, 0], places=9)

    def test_no_edge_in_noise(self):
        for name, idea in EVERY_IDEA.items():
            s = []
            fill = idea.fill
            for seed in range(4):
                p = fake(1200, 60, seed); w = idea.signal(p, **idea.params)
                r = bt.run_open_to_close(p, w, 0) if fill == "open_to_close" else bt.run(p, w, 0, 0, fill)
                s.append(stats.sharpe(r.gross[300:]))
            self.assertLess(abs(np.mean(s)), 1.2, name)

    def test_finds_a_planted_reversal(self):
        p = fake(1200, 60, 3); r = np.diff(np.log(p.close), axis=0, prepend=np.log(p.close[:1]))
        for t in range(1, 1200): r[t] = r[t] - .2 * r[t - 1]
        c = 50 * np.exp(np.cumsum(r, 0)); p.close = c; p.open = np.vstack([c[:1], c[:-1]])
        self.assertGreater(stats.sharpe(bt.run(p, sg.reversal_1d(p), 0, 0).gross[100:]), 5)


class Stats(unittest.TestCase):
    def test_summary_sharpe_interval(self):
        # 252 scored days with zero net mean. One year gives a 90% range of +/-1.645.
        net = np.r_[.5, np.tile([-.01, 0, .01], 84)]
        r = bt.Result(None, net + .001, net, np.ones(len(net)), None)
        row = stats.summary(r, np.arange(len(net)) > 0)
        self.assertEqual(row["days"], 252)
        np.testing.assert_allclose(row["sharpe_net_90"], [-1.645, 1.645], atol=.001)

    def test_sharpe_intervals_cover_known_values(self):
        # Daily volatility 1%, annual gross Sharpe 4 and net Sharpe 1.
        rng = np.random.default_rng(26)
        covered = {"gross": 0, "net": 0}
        for noise in rng.normal(0, .01, (1000, 60)):
            r = bt.Result(None, noise + .04 / np.sqrt(252), noise + .01 / np.sqrt(252), np.ones(60), None)
            row = stats.summary(r, np.ones(60, bool))
            for kind, true in (("gross", 4), ("net", 1)):
                lo, hi = row[f"sharpe_{kind}_90"]
                covered[kind] += lo <= true <= hi
        for count in covered.values():
            self.assertAlmostEqual(count / 1000, .90, delta=.03)

    def test_no_interval_for_flat_or_too_short_returns(self):
        for net in (np.zeros(100), np.array([-.01, .01])):
            r = bt.Result(None, net, net, np.ones(len(net)), None)
            row = stats.summary(r, np.ones(len(net), bool))
            self.assertIsNone(row["sharpe_net_90"])

    def test_known_values(self):
        self.assertAlmostEqual(stats.max_drawdown([.1, -.5, .2]), -.5)
        self.assertAlmostEqual(stats.max_drawdown([-.1, .5]), -.1)
        r = np.random.default_rng(0).normal(0, .01, 5000); self.assertAlmostEqual(stats.tstat(r, 0), r.mean() / r.std() * np.sqrt(5000), places=6)

    def test_hurdle_matches_simulation(self):
        g = np.random.default_rng(1); best = g.normal(0, 1, (20000, 20)).max(1).mean()
        self.assertAlmostEqual(np.mean([stats.luck_hurdle(g.normal(0, 1, 20)) for _ in range(3000)]), best, delta=.1)

    def test_chan_sample_size(self):
        """Chan: a daily-rule backtest Sharpe of 1 needs 681 points for 95% confidence the true Sharpe is >= 0."""
        n, sr = 681, 1 / np.sqrt(252); x = np.random.default_rng(2).normal(0, 1, n); x = (x - x.mean()) / x.std(ddof=1) * .01 + sr * .01
        self.assertAlmostEqual(stats.prob_sharpe(x), .95, delta=.01)


class StockData(unittest.TestCase):
    @unittest.skipUnless((data.CACHE / "stocks_visible.npz").exists(), "split the data first")
    def test_no_valid_open_blanked_by_later_prices(self):
        p = data.load("stocks")
        with np.load(data.CACHE / "stocks_visible.npz") as z:
            raw = z["open"]
        lost = np.isfinite(raw) & (raw > 0) & ~np.isfinite(p.open)
        if "GOOG" in p.names:
            lost[p.dates < "2014-04-03", p.names.index("GOOG")] = False
        self.assertEqual(np.count_nonzero(lost), 0)

    @unittest.skipUnless((data.CACHE / "stocks_visible.npz").exists(), "split the data first")
    def test_rebalance_on_last_session_of_each_full_month(self):
        p = data.load("stocks")
        w = sg.etf_trend(p, lookback=10, vol_days=10)
        ends = p.dates[~p.dates.to_period("M").duplicated(keep="last")]
        self.assertEqual(list(p.dates[np.isfinite(w).any(1)]), list(ends))

    def test_only_goog_is_blank_before_its_first_trading_day(self):
        p = fake(3, 2)
        p.names = ["GOOG", "GOOGL"]
        p.dates = pd.bdate_range("2014-04-02", periods=3)
        expected = {f: getattr(p, f).copy() for f in data.FIELDS}
        cleaned = data._clean(p)
        for f, bars in expected.items():
            bars[0, 0] = np.nan
            np.testing.assert_array_equal(getattr(cleaned, f), bars, err_msg=f)

    @unittest.skipUnless((data.CACHE / "stocks_visible.npz").exists(), "split the data first")
    def test_no_duplicate_stock_returns(self):
        p = data.load("stocks")
        returns = bt.close_returns(p).T
        valid = np.isfinite(returns) & (returns != 0)
        for i, r in enumerate(returns):
            for j in range(i):
                shared = valid[i] & valid[j]
                days = np.count_nonzero(shared)
                if days < 250:
                    continue
                # Allow for rounding in the cached float32 prices.
                same = np.abs(r[shared] - returns[j, shared]) <= 1e-6
                self.assertLessEqual(same.mean(), .30, f"{p.names[i]} and {p.names[j]} over {days} days")


class Holdout(unittest.TestCase):
    def test_only_logged_looks_need_the_full_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "results").mkdir()
            full = root / "etfs.npz"
            rows = dict(dates=np.array(["2020-12-31", "2021-01-04"], "datetime64[D]"),
                        names=["A"], cash=[0., 0.])
            np.savez(full, **rows, close=[[10.], [11.]])
            np.savez(root / "stocks.npz", **rows, **{f: [[10.], [11.]] for f in data.FIELDS})
            with patch.object(data, "ROOT", root), patch.object(data, "CACHE", root):
                with self.assertRaisesRegex(FileNotFoundError, "python -m alphalab.data split"):
                    data.load("etfs")
                visible = root / "etfs_visible.npz"
                visible.write_bytes(full.read_bytes())
                with self.assertRaisesRegex(ValueError, "python -m alphalab.data split"):
                    data.load("etfs")
                data.split()
                np.testing.assert_array_equal(data.load("stocks").open, [[10.]])
                np.testing.assert_array_equal(data.open_holdout("etfs", "test").close, [[10.], [11.]])
                full.unlink()
                np.testing.assert_array_equal(data.load("etfs").close, [[10.]])
                with self.assertRaises(FileNotFoundError):
                    data.open_holdout("etfs", "missing")
                looks = json.loads((root / "results/holdout_looks.json").read_text())
                self.assertEqual([x["reason"] for x in looks], ["test", "missing"])

    def test_locked(self):
        with self.assertRaises(PermissionError): data.load("etfs", "holdout")

    @unittest.skipUnless((data.CACHE / "etfs_visible.npz").exists(), "split the data first")
    def test_default_load_stops_before_holdout(self):
        self.assertLess(data.load("etfs").dates[-1], pd.Timestamp(data.PERIODS["holdout"][0]))


if __name__ == "__main__": unittest.main()
