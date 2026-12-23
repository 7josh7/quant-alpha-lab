"""Written BEFORE the first backtest. Do not edit an entry after seeing its result; add a new one instead."""
from . import signals as s

# name: (claim, data, function, default parameters, cost in bp one-way, how it trades, neighbouring settings)
IDEAS = {
 "H1_etf_trend": ("Slow reaction to news makes asset-class trends persist for months.",
    "etfs", s.etf_trend, dict(lookback=252), 3, "next_close", [dict(lookback=63), dict(lookback=126), dict(lookback=189)]),
 "H2_reversal_1d": ("Yesterday's losers were pushed down by impatient sellers and bounce.",
    "stocks", s.reversal_1d, dict(universe=300), 5, "next_open", [dict(universe=150), dict(universe=500)]),
 "H3_reversal_5d": ("Same as H2 but slower, so costs bite less.",
    "stocks", s.reversal_multi, dict(lookback=5), 5, "next_open", [dict(lookback=3), dict(lookback=10), dict(lookback=20)]),
 "H4_gap_reversal": ("Opening gaps overshoot because orders pile up overnight.",
    "stocks", s.gap_reversal, dict(threshold=1.0), 5, "open_to_close", [dict(threshold=0.5), dict(threshold=1.5), dict(threshold=2.0)]),
 "H5_momentum_12_1": ("Winners of the past year keep winning (under-reaction).",
    "stocks", s.momentum_xs, dict(lookback=252), 5, "next_open", [dict(lookback=126), dict(lookback=189)]),
 "H6_shock_drift": ("Big news is absorbed slowly: heavy-volume moves continue.",
    "stocks", s.shock_drift, dict(sigmas=3.0, hold=20), 5, "next_open",
    [dict(sigmas=2.0, hold=20), dict(sigmas=4.0, hold=20), dict(sigmas=3.0, hold=10), dict(sigmas=3.0, hold=40)]),
}

GATE = """An idea goes to the holdout only if ALL hold, with the DEFAULT parameters and after costs:
 1. dev Sharpe >= 0.5   2. val Sharpe >= 0.3   3. at least 70% of neighbouring settings have dev Sharpe > 0
 4. deflated Sharpe on dev+val >= 0.95, counting every setting tried in this file."""

STUDY2 = """Registered after Study 1, before any model was trained.
Claim (Hands-On AI Trading, ch. 8): a model that predicts whether YOUR strategy wins tomorrow, and sits out
when it should lose, improves the strategy ("Corrective AI" / meta-labelling).
Primaries: H3 and H4, the only stock ideas with positive gross Sharpe in both dev and val.
Model: gradient-boosted trees, 14 market-state features, refit each January on all earlier days (5-day purge),
trade when P(profit) > 0.5. Scored from 2004 on.
It must beat, on VAL and after costs: (a) the primary, (b) 'trade when cross-sectional dispersion is above its
trailing 1-year median', (c) 'trade when the primary made money over the last 60 days', (d) the same model trained on
shuffled labels. And it must itself reach val Sharpe >= 0.3 with a 90% interval for the gain that excludes 0."""
