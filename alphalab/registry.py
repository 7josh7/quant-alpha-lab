"""Claims and settings were fixed before testing. Only the membership judgments came later.
After seeing a result, add a new idea instead of editing the original."""
from types import MappingProxyType
from typing import Callable, NamedTuple
from . import signals as s


class Idea(NamedTuple):
    claim: str
    kind: str
    signal: Callable
    params: dict
    bps: int  # one-way cost
    fill: str
    near: list
    direction: str
    reason: str
    excess: bool = False


def registry(entries):
    for name, idea in entries.items():
        if not isinstance(idea, Idea):
            raise ValueError(f"{name} needs an Idea with a direction and reason")
        if idea.direction not in ("flatters", "hurts", "either", "little"):
            raise ValueError(f"{name} direction must be flatters, hurts, either or little")
        reason = idea.reason
        if not isinstance(reason, str) or not reason.strip() or reason.splitlines() != [reason]:
            raise ValueError(f"{name} needs a one-line reason for the direction")
    return MappingProxyType(dict(entries))


IDEAS = registry({
 "H1_etf_trend": Idea("Slow reaction to news makes asset-class trends persist for months.",
    "etfs", s.etf_trend, dict(lookback=252), 3, "next_close", [dict(lookback=63), dict(lookback=126), dict(lookback=189)],
    "little", "Both sides trade funds. Hindsight enters through which funds we chose.", excess=True),
 "H2_reversal_1d": Idea("Yesterday's losers were pushed down by impatient sellers and bounce.",
    "stocks", s.reversal_1d, dict(universe=300), 5, "next_open", [dict(universe=150), dict(universe=500)],
    "flatters", "Longs avoid big bets on collapsing firms, likely outweighing short losses on rising future entrants."),
 "H3_reversal_5d": Idea("Same as H2 but slower, so costs bite less.",
    "stocks", s.reversal_multi, dict(lookback=5), 5, "next_open", [dict(lookback=3), dict(lookback=10), dict(lookback=20)],
    "flatters", "Longs skip repeated buys in failing firms, likely saving more than shorts lose on future entrants."),
 "H4_gap_reversal": Idea("Opening gaps overshoot because orders pile up overnight.",
    "stocks", s.gap_reversal, dict(threshold=1.0), 5, "open_to_close", [dict(threshold=0.5), dict(threshold=1.5), dict(threshold=2.0)],
    "either", "After a gap, longs avoid further falls in failing firms but shorts lose if future entrants rally into the close."),
 "H5_momentum_12_1": Idea("Winners of the past year keep winning (under-reaction).",
    "stocks", s.momentum_xs, dict(lookback=252), 5, "next_open", [dict(lookback=126), dict(lookback=189)],
    "hurts", "Year-long losers include future failures. Missing those shorts likely costs more than longs gain on entrants."),
 "H6_shock_drift": Idea("Big news is absorbed slowly: heavy-volume moves continue.",
    "stocks", s.shock_drift, dict(sigmas=3.0, hold=20), 5, "next_open",
    [dict(sigmas=2.0, hold=20), dict(sigmas=4.0, hold=20), dict(sigmas=3.0, hold=10), dict(sigmas=3.0, hold=40)],
    "either", "Longs can ride good news in future entrants, but shorts miss bad news in firms that shrink out."),
})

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


STUDY3 = """Registered on 2026-12-23, after both books were read and the ideas ranked, before H7 ran on any real data.
Claim: investors who cannot borrow overpay for risky stocks, so calm stocks earn more for their market risk (QT ch. 7).
Rule: at each month end, rank the 300 most traded stocks by trailing beta to their own average. Hold the calm half long and
the wild half short, weighted by distance from the middle rank. Size both sides to the same trailing beta, gross exposure 1.
Trade at the next open. Costs: 5 bp each way, 50 bp a year to borrow shares, and cash interest on the net amount invested.
It passes only if ALL hold, with the default setting and after costs:
 1. to 4. as in GATE; the settings tried are the 23 of Study 1 plus the 5 here.
 5. In dev and in val, its beta to the average liquid stock is between -0.2 and 0.2, or it is a market bet in disguise.
 6. The part not explained by that average has a positive mean in both dev and val.
A pass is still only a lead until it is compared with the known factors, which needs a file we have not downloaded."""

STUDY3_NOTES = """2026-12-23, written after the result.
The market average uses stocks that were liquid the day before. A stock needs about 80% of the days in the window.
Scoring starts at row 280 as in Study 1. The first run missed five month ends. We restored them later."""

LATER_IDEAS = registry({
 "H7_calm_minus_wild": Idea("Investors who cannot borrow overpay for risky stocks, so calm ones earn more for their risk.",
    "stocks", s.calm_minus_wild, dict(lookback=252, universe=300), 5, "next_open",
    [dict(lookback=126), dict(lookback=504), dict(universe=150), dict(universe=500)],
    "hurts", "The short side misses wild firms that failed and includes wild ones that later grew into the index.", excess=True),
})
