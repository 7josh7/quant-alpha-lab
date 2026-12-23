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

STUDY4 = """Registered on 2026-12-23, before H8 or H9 ran on any real data, and corrected the same day after a review, still before.
Known by then: the filing table exists and lands on the right days (stocks move 3.8% on earnings days in dev). H3, which H8
repairs, made a net Sharpe near 0.1 in val, and H6, a rough version of H9, made -0.78.
News is an 8-K filing. Earnings news is an 8-K with item 2.02 (item 12 before August 2004). A filing after 4 pm counts for the
next day. Only stocks that filed an 8-K in the past 365 days are traded. Two share classes of a company count as two stocks.
H8 claim: a move without company news was made by someone in a hurry, so it partly comes back (QT ch. 3).
H8 rule: H3 (fade the 5-day move against the average of the 300 most traded stocks, in five overlapping slices), but a slice
takes only stocks with no 8-K on the five days of the move. Slices already held stay on when news arrives.
Settings tried: 5 days, and 3, 10 and 20. Each changes the move, the days without news and the number of slices together.
H9 claim: investors take in earnings news slowly, so the first move goes on for weeks (QT ch. 7).
H9 rule: when one of the 300 moves at least 1 usual day (standard deviation of the 60 days before) against their average on the
day its earnings news counts, follow it for 40 days with 2% per event and hedge the net with all 300. Gross never exceeds 1, and
that limit will usually bind, so an event often gets less than 2%. Two events in one stock add up or cancel.
Settings tried: that one, 20 and 60 days, and 0.5 and 2 usual days.
Both: trade at the next open, 5 bp each way, 50 bp a year to borrow. Dev is 2004-2015, since earnings are not marked before. Val
is 2016-2020. Each passes only if ALL hold, with the default setting and after costs:
 1. to 4. as in GATE. The luck hurdle counts 71 tries: 45 in the log, 14 before the log existed, and 12 here (4 and 5 settings,
    3 comparisons). Its spread comes from the dev Sharpes of Study 1, Study 3 and the idea's own settings.
 5. In dev and in val, its beta to the average liquid stock is between -0.2 and 0.2.
 6. News must be what matters: in dev and in val, its moves earn more from the next open to the end of the holding time, over the
    average liquid stock and before costs, than moves of the other kind with the same mix of sizes. H8: quiet against news, sizes
    0-1, 1-2 and over 2 usual 5-day moves. H9: earnings days against all other days, sizes 1-2, 2-3 and over 3 usual days.
 7. H8 only: in dev and in val, a higher net Sharpe than the same rule on all moves.
Mark 4 needs a Sharpe of about 2.4 over both periods, so a pass is unlikely. If only mark 4 fails, the idea is a lead: it stays on
the list for new data, and the holdout stays closed.
Known weakness: a press release can come out up to four business days before its 8-K. So some quiet moves had news, and H9 can
follow the wrong day. Both ideas refine ones whose val result we had seen, so val is weaker evidence than for a new idea."""
STUDY4_TRIES = 71
STUDY4_NOTES = """2026-12-23, written after the result. No rule, setting or pass mark changed.
The first run scored mark 6 wrongly: it sold at the close one night before the backtest does, and it scored some moves of late 2015
with prices of 2016. The second run sells at the same open as the backtest and leaves out moves still held when a period ends.
It also gives the 90% range of the difference, which mark 6 does not use.
Mark 6 is a sum of its own, so the log does not see its two comparisons. They are in the 12.
A usual 5-day move is the standard deviation of the last 60 daily moves, those five included, times the root of 5, as in H3.
Moves in mark 6 are matched only by size class, not by day or by number."""

NEWS_IDEAS = registry({
 "H8_quiet_reversal": Idea("A move without company news was made by someone in a hurry, so it partly comes back.",
    "stocks", s.quiet_reversal, dict(lookback=5), 5, "next_open", [dict(lookback=3), dict(lookback=10), dict(lookback=20)],
    "flatters", "Longs skip fallen stocks that never recovered, as in H3."),
 "H9_earnings_drift": Idea("Investors take in earnings news slowly, so the first move goes on for weeks.",
    "stocks", s.earnings_drift, dict(hold=40, min_move=1.0), 5, "next_open",
    [dict(hold=20), dict(hold=60), dict(min_move=.5), dict(min_move=2.0)],
    "either", "Longs ride good news in firms that later grew into the index, but shorts miss bad news in firms that failed."),
})

STUDY5 = """Registered on 2026-12-23, before any of it ran on any prices. It runs on QuantConnect, whose prices include companies that failed.
Known by then: H9 failed in study 4 on large stocks that survived. Its net Sharpe was 0.23 in dev and -0.02 in val, and it broke even
at 4.8 bp in val, while moves on earnings days earned more than other moves in both periods. So val is not fresh for the idea, and
some of these stocks were in study 4 too. The author, an AI model, also knows published work that finds this drift stronger in small
stocks.
Claim: as H9. Investors take in earnings news slowly, and more slowly where fewer of them look.
Rule and settings: exactly those of H9, with its five settings. What differs is the stocks, the costs, and what is needed because
stocks can now vanish. QuantConnect's own orders are not used, since a free test may place only 10,000. The program holds a copy of our
signal, backtest and scoring code and does its own accounting. The log of tries cannot see it, so its tries are added by hand below.
Prices: QuantConnect's daily prices from 2003, adjusted for splits and dividends. The adjustment leaves dollar volume as it was.
A missing opening price is replaced by the close of that day.
Stocks: every day, those ranked 301 to 1,300 by median dollar volume over the past 60 days (at least 40 present). They replace the 300
in every part of the rule. As in the code of study 4, a move is measured against the average of the stocks ranked the day before, and
the hedge and mark 6 use those ranked the same day. A stock already followed after its earnings is kept if it leaves the ranks.
 - First come companies for which QuantConnect has company data. That leaves out funds, foreign shares traded as receipts, and shares
   not on an exchange. The data's other fields are not used, since many hold today's values on past dates.
 - Of those, the 2,500 with the highest dollar volume on the first trading day of each month are added to a list. A stock on the list
   has prices from the next trading day on, never earlier ones, so it can be ranked after 40 days. It stays until its prices end.
 - Its SEC company number, from the company data or else the symbol list, links it to data/releases.txt. The number is read again each
   month, and a release counts if the stock had that number at the latest reading. The first number found also serves earlier days. A
   stock without a number can be ranked and hedged with, but has no earnings days.
Earnings day: as in study 4, the first trading day whose 4 pm close came after the filing.
Costs: 15 bp each way, three times what we charge the 300 largest, for wider spreads and more market impact. 100 bp a year to borrow,
twice as much, since fewer shares of smaller companies are held by lenders. Both are judgements. The break-even cost is printed, so another view of costs can be checked.
A day without a price, with prices later: the last close stands in for it, so a position is kept and the move on return counts.
A trade due on such a day is made at that last close.
When prices end before 2020-12-31: every position in the stock, hedge included, is closed at its last close, the usual cost is charged,
and its earnings moves no longer count. If the last close is below half the highest close of the 120 trading days up to it, the company
counts as failed: a long position loses another 55% of its value on the next trading day. That is the loss Shumway and Warther (1999)
found for failed Nasdaq companies, larger than the 30% of Shumway (1997) for the other exchanges. A short position gains nothing extra,
so both sides get the less favourable treatment. A company that sank slowly is missed, which favours longs.
Data checks, all needed before any profit is computed. If one fails, the program names it and stops. "Seen" stocks are ranked that day
and had an earnings release in the past 365 days.
 A. At least 7 of these 8 are on the list, with prices ending in the year given: Lehman (LEH), Bear Stearns (BSC), Countrywide (CFC) and
    Circuit City (CC) 2008, Blockbuster (BBI) 2010, RadioShack (RSH) 2015, SunEdison (SUNE) 2016, Sears Holdings (SHLD) 2018.
 B. On at least 99% of days from 2004 there are 1,000 ranked stocks.
 C. In dev and in val, at least 80% of ranked stocks are seen, on average over days (study 4 saw filings of any kind for 90%, 94%).
 D. In each year from 2004 to 2020, earnings days of seen stocks, divided by the average number seen, are between 3 and 5.5.
 E. In dev and in val, the average size of the daily return of seen stocks, up or down, is at least 2 times as large on earnings days as
    on their other days (2.7 and 2.9 for study 4's stocks).
 F. Of the stocks that were ranked at some time and failed, at least 60% had an earnings release in the 365 days up to their last price.
    Otherwise the missing links would be mostly failed companies, the very ones this study is for. If none failed, the check fails.
Only a fault in reading the data may be repaired after a failed check. If a fault in the program is found after profits were seen, it is
described, both results are kept, the later one counts, and its 8 tries are added to the 79. Every run is noted in issue 48. If a check
keeps failing, the idea stays untested here, and the user decides what comes next.
Periods: dev is 2004-2015, val is 2016-2020. 2021 on stays sealed: the program's end date is 2020-12-31, no data can be asked for after
it, the earnings table ends there, and the program stops if any date it holds is later.
Pass marks: 1 to 6 as registered for H9 in study 4, with the default setting and after all costs above. In mark 5 beta is to the average
ranked stock. Mark 6 compares earnings days with other days of seen stocks. If a stock's prices end during the holding time, mark 6 uses
its last close, less 55% if it failed, on both sides of the comparison and in the average. A move counts only if the stock still has
a price the next day.
The luck hurdle counts 79 tries: the 71 of study 4 and 8 here (5 settings, mark 6, and the two sums of the comparison below). Its spread
comes from the dev Sharpes of studies 1 and 3 and of the five settings here, the same recipe as in study 4.
Comparison, not part of the verdict: the default setting on ranks 1 to 300 at study 4's costs, with its own mark 6 and the same treatment
when prices end. Its lower costs favour it, so compare the results before costs. It has other data than study 4, so it can suggest,
but not prove, whether missing companies or smaller stocks explain a difference.
What follows once it is scored: all marks met, a second builder repeats it and the user decides about the holdout. Only mark 4 missed, it is a lead, and
the user decides whether data we can keep are worth paying for. Anything else, H9 is dropped, and no other ranks, costs or settings
are tried on it."""
STUDY5_TRIES = 79
STUDY5_SETUP = dict(ranks=(301, 1300), listed=2500, cost_bps=15, borrow_bps=100, failed_below=.5, failed_days=120, failed_loss=.55,
                    comparison=(300, 5, 50))             # ranks, cost and borrow cost of the comparison
STUDY5_CHECKS = dict(known={"LEH": 2008, "BSC": 2008, "CFC": 2008, "CC": 2008, "BBI": 2010, "RSH": 2015, "SUNE": 2016, "SHLD": 2018},
                     known_least=7, full_days=.99, seen=.8, releases=(3, 5.5), move=2, linked=.6)
