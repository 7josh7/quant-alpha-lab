import unittest
import numpy as np, pandas as pd
from alphalab import backtest as bt, data, profile, stats
from alphalab.registry import IDEAS, LATER_IDEAS

EVERY_IDEA = {**IDEAS, **LATER_IDEAS}


def panel(op, close):
    dates = pd.bdate_range("2019-01-02", periods=len(op))
    o, c = (np.array(x, float).reshape(len(op), -1) for x in (op, close))
    names = list(range(o.shape[1]))
    return data.Panel(dates, names, o, np.maximum(o, c), np.minimum(o, c), c, np.ones_like(c), np.zeros(len(op)))


class Profile(unittest.TestCase):
    def test_break_even_keeps_borrowing_at_zero_trading_cost(self):
        p = panel([100, 100, 100], [100, 100, 100])
        r = bt.run(p, np.array([[-1.], [np.nan], [0.]]), 5, borrow_bps=252)
        # One $100 sale, two days of borrowing at a cent each. Need a 2 bp rebate.
        self.assertAlmostEqual(stats.summary(r, slice(None))["breakeven_bps"], -2)
        np.testing.assert_allclose(r.borrow, [0, .0001, .0001])

    def test_cost_on_value_at_each_fill(self):
        p = panel([100, 100, 110], [100, 100, 110])
        for fill in ("next_open", "next_close"):
            with self.subTest(fill=fill):
                r = bt.run(p, np.array([[1.], [-1.], [0.]]), 5, 0, fill)
                # Sell $110 and short $110. At 5 bp that costs $0.11 per $100.
                self.assertAlmostEqual(r.net[2], .0989)
                self.assertAlmostEqual(r.turnover[2], 2)
                # The study breaks even at $10 of fees on $100 + $220 traded.
                self.assertAlmostEqual(stats.summary(r, slice(None))["breakeven_bps"], 312.5)
        with self.subTest(fill="open_to_close"):
            r = bt.run_open_to_close(panel([100], [110]), np.array([[-1.]]), 5)
            # Short $100, cover $110. Lose $10 plus $0.105.
            self.assertAlmostEqual(r.net[0], -.10105)
            self.assertAlmostEqual(r.turnover[0], 2)

    def test_saved_report_covers_each_idea_and_scored_year(self):
        lines = (data.ROOT / "results/profile.txt").read_text().splitlines()
        for name in EVERY_IDEA:
            rows = [line.split() for line in lines if line.split()[:1] == [name]]
            self.assertEqual([row[1] for row in rows[:2]], ["dev", "val"], name)
            self.assertEqual(len(rows), 3)  # Also one row for months and days under water.
        years = [line.split() for line in lines if line[:4].isdigit()]
        for name, idea in EVERY_IDEA.items():
            first = 2008 if idea.kind == "etfs" else 2001
            scored = [int(row[0]) for row in years if row[1] == name.split("_")[0]]
            self.assertEqual(scored, list(range(first, 2021)), name)

    @unittest.skipUnless((data.CACHE / "stocks_visible.npz").exists(), "split the data first")
    def test_h3_sides_add_to_gross_daily_and_in_both_periods(self):
        from study1 import simulate, start
        from profile_ideas import period_row

        p = data.load("stocks")
        name = "H3_reversal_5d"
        idea = IDEAS[name]
        r = simulate(p, idea, idea.params)
        np.testing.assert_allclose(r.sides.sum(1), r.gross, atol=1e-12)
        daily = profile.daily_capacity(p, r.orders)
        for period in ("dev", "val"):
            m = start(p) & data.mask(p.dates, period)
            long, short = profile.annual_sides(r, m)
            self.assertAlmostEqual(long + short, r.gross[m].mean() * 252)
            row = period_row(name, period, r, m, daily)
            self.assertIn(f"{long:.2%}", row)
            self.assertIn(f"{short:.2%}", row)

    def test_capacity_uses_the_tightest_order_and_previous_20_days(self):
        prices = [[5000, 100]] * 24
        p = panel(prices, prices)
        p.volume[20:, 1] = 21
        orders = np.zeros_like(p.close)
        orders[20:23] = [.5, .1]
        # Smaller order binds. Prior dollar volume is $100, $200, $300.
        # Capital limits are $10, $20, $30. Day 24 has no order.
        daily = profile.daily_capacity(p, orders)
        np.testing.assert_allclose(profile.capacity_percentiles(daily[20:]), [20, 11])

    def test_intraday_order_counts_only_entry(self):
        p = panel([100, 100], [100, 100])
        r = bt.run_open_to_close(p, np.array([[-.25], [-.25]]), 5)
        np.testing.assert_allclose(r.orders[:, 0], [.25, .25])

    def test_order_uses_drift_through_close_and_next_open(self):
        p = panel([100, 100, 200, 200], [100, 150, 200, 200])
        r = bt.run(p, np.array([[.5], [.5], [np.nan], [0.]]), 0)
        # $50 in stock doubles alongside $50 cash. Sell back from 2/3 to 1/2.
        np.testing.assert_allclose(r.orders[:, 0], [0, .5, 1/6, 0])

    def test_annual_gross_uses_all_scored_days_including_flat_days(self):
        p = panel([100, 100, 100], [120, 101, 100])
        r = bt.run_open_to_close(p, np.array([[1.], [-.5], [0.]]), 5)
        np.testing.assert_allclose(profile.annual_sides(r, np.array([False, True, True])), [0, -.63])

    def test_open_to_close_splits_by_position_sign_even_on_losses(self):
        p = panel([[100, 100]], [[90, 80]])
        r = bt.run_open_to_close(p, np.array([[.5, -.5]]), 5)
        np.testing.assert_allclose(r.sides[0], [-.05, .10])
        self.assertAlmostEqual(r.sides[0].sum(), r.gross[0])

    def test_close_fill_finances_the_positions_held_all_day(self):
        p = panel([100, 100, 110, 110], [100, 100, 110, 110])
        p.cash[:] = .01
        r = bt.run(p, np.array([[.5], [-1.], [0.], [0.]]), 0, 252, fill="next_close", excess=True)
        # Half long earns 5% less 0.5% cash. The flat-price short earns 1% less 1 bp borrow.
        self.assertAlmostEqual(r.gross[2], .045)
        np.testing.assert_allclose(r.sides, [[0, 0], [0, 0], [.045, 0], [0, .01]])
        np.testing.assert_allclose(r.net, [0, 0, .045, .0099])
        np.testing.assert_allclose(r.sides.sum(1), r.gross)

    def test_switch_at_open_earns_overnight_long_then_intraday_short(self):
        p = panel([100, 100, 110], [100, 100, 99])
        r = bt.run(p, np.array([[1.], [-1.], [0.]]), 5)
        # $100 grows to $110 before switching, so the short earns $11.
        np.testing.assert_allclose(r.sides[2], [.10, .11])
        self.assertAlmostEqual(r.sides[2].sum(), r.gross[2])

    def test_underwater_days_include_the_start_and_unrecovered_end(self):
        net = np.array([-.5, 0, 1, -.5, .5, 0])  # Back to par on day 3.
        self.assertEqual(profile.underwater_days(net[:3]), 2)
        self.assertEqual(profile.underwater_days(net), 3)

    def test_only_months_with_a_compounded_gain_count(self):
        dates = pd.to_datetime(["2019-12-30", "2019-12-31", "2020-01-02", "2020-02-03"])
        net = np.array([.20, -.18, 0, .01])  # December loses 1.6%.
        self.assertAlmostEqual(profile.winning_months(dates, net), 1 / 3)

    def test_net_sharpe_by_calendar_year(self):
        dates = pd.bdate_range("2019-12-27", periods=6)
        net = np.array([0, .01, .02, -.02, -.01, 0])
        years = profile.yearly_sharpe(dates, net)
        self.assertEqual(list(years), [2019, 2020])
        np.testing.assert_allclose([s for days, s, interval in years.values()], [15.874508, -15.874508])
