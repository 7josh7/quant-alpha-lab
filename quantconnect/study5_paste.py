"""Study 5 of quant-alpha-lab: made by quantconnect/build.py, do not edit. Rules: STUDY5 in alphalab/registry.py."""
from __future__ import annotations
from AlgorithmImports import *
import dataclasses, warnings
from typing import NamedTuple
import numpy as np, pandas as pd
from scipy import stats as st
from scipy.special import nctdtrinc
warnings.filterwarnings("ignore")
SETUP = {'ranks': (301, 1300), 'listed': 2500, 'cost_bps': 15, 'borrow_bps': 100, 'failed_below': 0.5, 'failed_days': 120, 'failed_loss': 0.55, 'comparison': (300, 5, 50)}
CHECKS = {'known': {'LEH': 2008, 'BSC': 2008, 'CFC': 2008, 'CC': 2008, 'BBI': 2010, 'RSH': 2015, 'SUNE': 2016, 'SHLD': 2018}, 'known_least': 7, 'full_days': 0.99, 'seen': 0.8, 'releases': (3, 5.5), 'move': 2, 'linked': 0.6}
BEFORE = [0.585811, 0.272226, 0.404075, 0.410547, -1.047523, -0.826366, -1.391526, 0.390876, 0.099529, 0.203934, 0.119081, 2.091694, 2.845291, 1.485685, 0.95857, -0.012246, -0.233391, -0.163482, -0.368638, -0.525802, -0.436613, -0.682579, -0.486156, 0.256246, 0.274259, 0.422041, 0.16109, 0.466791]
SETTINGS = [{'hold': 40, 'min_move': 1.0}, {'hold': 20, 'min_move': 1.0}, {'hold': 60, 'min_move': 1.0}, {'hold': 40, 'min_move': 0.5}, {'hold': 40, 'min_move': 2.0}]
STUDY5_TRIES = 79
DAYS = 252
RELEASES = 'https://raw.githubusercontent.com/7josh7/quant-alpha-lab/bd364b93542d2009aeabc4ba46cf868208f3f635/data/releases.txt'
RELEASED = 347292
HEAD = ['Study 5 of quant-alpha-lab. Releases from commit bd364b9.']
PERIODS = {'dev': ('2000-01-01', '2015-12-31'), 'val': ('2016-01-01', '2020-12-31')}
@dataclasses.dataclass
class Panel:
    dates: pd.DatetimeIndex
    names: list
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    cash: np.ndarray          # daily return on cash
    source: str = ""          # which real prices these are; empty for made-up ones

    def until(self, end) -> "Panel":
        n = int(self.dates.searchsorted(pd.Timestamp(end), side="right"))
        return self.head(n)

    def head(self, n) -> "Panel":
        return Panel(self.dates[:n], self.names, *(getattr(self, f)[:n] for f in FIELDS), self.cash[:n], self.source)
@dataclasses.dataclass
class Result:
    dates: object
    gross: np.ndarray      # daily return before costs
    net: np.ndarray        # after trading costs and stock-borrow fees
    turnover: np.ndarray   # sum |trades| / capital, one-way
    weights: np.ndarray    # weights held during day t
    sides: np.ndarray | None = None  # daily gross contributions, long then short
    orders: np.ndarray | None = None  # absolute weight changes, entry only for intraday trades
    traded: np.ndarray | None = None  # value traded / previous close capital
    borrow: np.ndarray | None = None  # daily stock-borrow fee / capital
def _sides(w, returns):
    long = (np.maximum(w, 0) * returns).sum(axis=-1)
    short = (np.minimum(w, 0) * returns).sum(axis=-1)
    return np.stack((long, short), axis=-1)
def legs(p):
    prev = np.vstack([np.full((1, p.close.shape[1]), np.nan), p.close[:-1]])
    return p.open / prev - 1, p.close / p.open - 1
def close_returns(p):
    r = np.full_like(p.close, np.nan)
    r[1:] = p.close[1:] / p.close[:-1] - 1
    return r
def run(p, decision, cost_bps, borrow_bps=50.0, fill="next_open", excess=False, long_loss=None) -> Result:
    T, N = p.close.shape
    if fill == "next_open":
        before, after = legs(p)
    elif fill == "next_close":
        before, after = close_returns(p), np.zeros((T, N))
    else:
        raise ValueError(fill)
    before, after = np.nan_to_num(before), np.nan_to_num(after)
    tradable = np.isfinite(p.open if fill == "next_open" else p.close)
    h = np.zeros(N)
    sides = np.zeros((T, 2))
    orders = np.zeros((T, N))
    traded = np.zeros(T)
    borrow = np.zeros(T)
    gross, cost, turn, W = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros((T, N))
    for t in range(1, T):
        if fill == "next_close":
            W[t] = h
        lost = np.maximum(h, 0) @ long_loss[t] if long_loss is not None else 0.0
        r1 = h @ before[t] - lost
        sides[t] = _sides(h, before[t]) - (lost, 0.0)
        h = h * (1 + before[t]) / (1 + r1)
        target = decision[t - 1]
        if np.isfinite(target).any():
            new = np.where(tradable[t], np.nan_to_num(target), 0.0)
            orders[t] = np.abs(new - h)
            turn[t] = orders[t].sum()
            h = new
        if fill == "next_open":
            W[t] = h
        r2 = h @ after[t]
        # The second leg starts with the capital left by the first.
        cash = p.cash[t] if excess else 0.0
        sides[t] += _sides(W[t], (1 + r1) * after[t] - cash)
        h = h * (1 + after[t]) / (1 + r2)
        gross[t] = (1 + r1) * (1 + r2) - 1 - (p.cash[t] * W[t].sum() if excess else 0.0)
        traded[t] = turn[t] * (1 + r1)
        borrow[t] = np.maximum(-W[t], 0).sum() * borrow_bps / 1e4 / 252
        cost[t] = traded[t] * cost_bps / 1e4 + borrow[t]
    looks.tried(p, decision, fill)
    return Result(p.dates, gross, gross - cost, turn, W, sides, orders, traded, borrow)
class Events(NamedTuple):
    news: np.ndarray
    earnings: np.ndarray
    visible: np.ndarray    # filed something in the past 365 days, so silence means no news
def events(p, t):
    t = t[t.name.isin(p.names)]
    day = t.time.dt.normalize() + pd.to_timedelta((t.time.dt.hour >= 16).astype(int), unit="D")
    t, day = t[day >= p.dates[0]], day[day >= p.dates[0]]
    row, col = p.dates.searchsorted(day), pd.Index(p.names).get_indexer(t.name)
    def mark(keep):
        x = np.zeros((len(p.dates), len(p.names)), bool); keep = keep & (row < len(x))
        x[row[keep], col[keep]] = True
        return x
    news = mark(np.ones(len(t), bool))
    today = p.dates.to_numpy("datetime64[D]").astype(float)[:, None]
    last = np.maximum.accumulate(np.where(news, today, -np.inf))
    return Events(news, mark(t.earnings.to_numpy(bool)), today - last <= 365)
def _roll(x, n, f, minp=None):
    return getattr(pd.DataFrame(x).rolling(n, min_periods=minp or n), f)().to_numpy()
def _lag(x, n=1):
    y = np.full_like(x, np.nan, dtype=float); y[n:] = x[:-n]; return y
def liquid(p, n):
    first, last = n if isinstance(n, tuple) else (1, n)
    dv = _roll(p.close * p.volume, 60, "median", 40).copy(order="K"); dv[~np.isfinite(p.close)] = np.nan
    rank = pd.DataFrame(-dv).rank(axis=1).to_numpy()
    return np.ascontiguousarray((first <= rank) & (rank <= last))      # a fixed memory order keeps the last digit of later sums
def surprise(p, universe=300):
    r = close_returns(p) - average_liquid(p, universe)[:, None]
    return r / _lag(_roll(r, 60, "std", 40))
def average_liquid(p, n, returns=None):
    was_liquid = _lag(liquid(p, n).astype(float)) == 1
    r = close_returns(p) if returns is None else returns
    return np.nanmean(np.where(was_liquid, r, np.nan), axis=1)
def _follow(e, ok, hold, alive):
    held = _roll(e, hold, "sum", 1).copy(order="K"); held[~alive] = 0      # same memory order, so sums round as they always did
    w = held / 50.0                                   # 2% per event
    w = w - np.where(ok, w.sum(1, keepdims=True) / np.maximum(ok.sum(1, keepdims=True), 1), 0)   # hedge the net
    g = np.abs(w).sum(1, keepdims=True)
    return w / np.maximum(g, 1.0)
def _events(p, table):
    return filings.events(p, filings.load() if table is None else table)
def earnings_drift(p, hold=40, min_move=1.0, universe=300, table=None):
    ok = liquid(p, universe); e = _events(p, table); z = surprise(p, universe)
    return _follow(np.where(ok & e.visible & e.earnings & (np.abs(z) >= min_move), np.sign(z), 0.0), ok, hold,
                   np.isfinite(p.close))
def sharpe(r):
    r = np.asarray(r); s = r.std(ddof=1)
    return float(r.mean() / s * np.sqrt(DAYS)) if len(r) > 2 and s > 0 else 0.0
def sharpe_with_interval(r):
    s, n = sharpe(r), len(r)
    if n < 3 or np.ptp(r) == 0:
        return s, None
    # For iid normal daily returns, k * sample Sharpe ~ noncentral t(n-1, k * true Sharpe).
    # Invert the 95th and 5th percentiles with k = sqrt(n/252) for annual Sharpes.
    k = np.sqrt(n / DAYS)
    lo, hi = nctdtrinc(n - 1, [.95, .05], s * k) / k
    return s, (float(lo), float(hi))
def format_sharpe(s, interval):
    if interval is None:
        return f"{s:.2f} [n/a]"
    lo, hi = interval
    return f"{s:.2f} [{lo:.2f}, {hi:.2f}]"
def max_drawdown(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())
def tstat(r, lags=10):
    x = np.asarray(r) - np.mean(r); n = len(x)
    v = x @ x / n + 2 * sum((1 - k / (lags + 1)) * (x[k:] @ x[:-k]) / n for k in range(1, lags + 1))
    return float(np.mean(r) / np.sqrt(v / n)) if v > 0 else 0.0
def prob_sharpe(r, benchmark=0.0):
    r = np.asarray(r); sr = sharpe(r) / np.sqrt(DAYS); b = benchmark / np.sqrt(DAYS)
    v = 1 - st.skew(r) * sr + (st.kurtosis(r, fisher=False) - 1) / 4 * sr ** 2
    return float(st.norm.cdf((sr - b) * np.sqrt(len(r) - 1) / np.sqrt(max(v, 1e-12))))
def luck_hurdle(trial_sharpes, tries=None):
    s = np.asarray(trial_sharpes); n = tries or len(s)
    if n < 2: return 0.0
    g = 0.5772156649
    return float(s.std(ddof=1) * ((1 - g) * st.norm.ppf(1 - 1 / n) + g * st.norm.ppf(1 - 1 / (n * np.e))))
def deflated_sharpe(r, trial_sharpes, tries=None):
    return prob_sharpe(r, luck_hurdle(trial_sharpes, tries))
def gate(dev, val, near, dsr, trials, tries=None):
    return {
        "1. dev Sharpe at least 0.5": dev >= .5,
        "2. val Sharpe at least 0.3": val >= .3,
        "3. at least 70% of neighbours positive in dev": np.mean([x > 0 for x in near]) >= .7,
        f"4. deflated Sharpe at least 0.95 (it is {dsr:.2f}, hurdle {luck_hurdle(trials, tries):.2f}, "
        f"{f'{tries} tries' if tries else f'{len(trials)} settings'})": dsr >= .95}
def summary(res, m):
    n, g = res.net[m], res.gross[m]
    traded = (res.traded if res.traded is not None else res.turnover)[m].mean()
    borrow = res.borrow[m].mean() if res.borrow is not None else 0
    net, net_90 = sharpe_with_interval(n)
    gross, gross_90 = sharpe_with_interval(g)
    return {"sharpe_gross": gross, "sharpe_gross_90": gross_90,
            "sharpe_net": net, "sharpe_net_90": net_90,
            "ann_net": float(n.mean() * DAYS),
            "ann_vol": float(n.std(ddof=1) * np.sqrt(DAYS)), "t": tstat(n), "maxdd": max_drawdown(n),
            "turnover_day": float(res.turnover[m].mean()),
            "breakeven_bps": float((g.mean() - borrow) / traded * 1e4) if traded > 0 else float("nan"),
            "days": len(n)}
def against(net, m):
    beta = np.cov(net, m)[0, 1] / m.var(ddof=1)
    left = net - beta * m
    s, interval = stats.sharpe_with_interval(left)
    return {"beta": float(beta), "left_per_year": float(left.mean() * stats.DAYS),
            "left_sharpe": s, "left_sharpe_90": interval}
def matched(p, move, ours, others, ok, edges, hold, period):
    later, held = np.full_like(p.open, np.nan), np.zeros(len(p.open), bool)
    later[:-hold - 1] = p.open[hold + 1:] / p.open[1:-hold] - 1
    held[:-hold - 1] = period[hold + 1:]
    later -= np.nanmean(np.where(ok, later, np.nan), axis=1, keepdims=True)
    size = np.digitize(np.abs(move), edges)
    seen = (period & held)[:, None] & np.isfinite(later) & np.isfinite(move) & (size > 0)
    quarter = pd.factorize(p.dates.to_period("Q"))[0]; shape = quarter.max() + 1, len(edges)
    total, count = np.zeros((2, *shape)), np.zeros((2, *shape))
    for g, who in enumerate((ours, others)):
        day, stock = np.nonzero(seen & who); cell = quarter[day], size[day, stock] - 1
        np.add.at(total[g], cell, (np.sign(move) * later)[day, stock]); np.add.at(count[g], cell, 1)

    def score(times):
        n, s = np.tensordot(count, times, (1, 0)), np.tensordot(total, times, (1, 0))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(n[0] > 0, s / n * n[0] / n[0].sum(), 0).sum(1) * 1e4 if n[0].sum() else np.full(2, np.nan)
    draw = np.flatnonzero(count.sum((0, 2))); a, b = score(np.ones(shape[0]))
    if not len(draw): return a, b, np.nan, np.nan
    g = np.random.default_rng(0)
    gaps = [np.subtract(*score(np.bincount(g.choice(draw, len(draw)), minlength=shape[0]))) for _ in range(2000)]
    return a, b, *np.nanquantile(gaps, (.05, .95))
def own_marks(base, similar, every=None):
    both = lambda f: all(f(q) for q in ("dev", "val"))
    marks = {"5. beta between -0.2 and 0.2 in both periods": both(lambda q: abs(base[q]["beta"]) <= .2),
             "6. earns more than moves of similar size of the other kind, in both periods": both(lambda q: similar[q][0] > similar[q][1])}
    if every: marks["7. net Sharpe above fading every move, in both periods"] = both(
        lambda q: base[q]["sharpe_net"] > every[q]["sharpe_net"])
    return marks
def table(rows, per):
    out = [f"{'setting':42}period days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}{'net/yr':>8}{'worst fall':>12}"
           f"{'beta':>7}{'break-even':>12}"]
    for r in rows:
        for q in per:
            x = r[q]; label = ", ".join(f"{k} {v}" for k, v in r["params"].items()) if q == "dev" else ""
            out.append(f"{label:42}{q:6}{x['days']:5}{stats.format_sharpe(x['sharpe_gross'], x['sharpe_gross_90']):>22}"
                       f"{stats.format_sharpe(x['sharpe_net'], x['sharpe_net_90']):>22}{x['ann_net']:8.1%}{x['maxdd']:12.1%}"
                       f"{x['beta']:7.2f}{x['breakeven_bps']:9.1f} bp")
    return "\n".join(out)
def compared(similar, a, b):
    return "; ".join(f"{q} {a} {x[0]:+.1f} bp, {b} {x[1]:+.1f} bp, difference {x[0] - x[1]:+.1f} [{x[2]:+.1f}, {x[3]:+.1f}]"
                     for q, x in similar.items())
def verdict(checks):
    missed = [k for k, ok in checks.items() if not ok]
    return "PASS" if not missed else "fail, but a lead" if all(k[0] == "4" for k in missed) else "fail"
class Settled(NamedTuple):
    panel: data.Panel        # days without a price filled with the last close, until the prices end
    exits: data.Panel        # the same, but after the end it shows what a position was worth
    last: np.ndarray         # row of each stock's last price
    failed: np.ndarray
    long_loss: np.ndarray    # days x stocks: share of a long position lost the day after the end
def settle(p, setup):
    T, N = p.close.shape; day, each = np.arange(T)[:, None], np.arange(N)
    has = np.isfinite(p.close); last = T - 1 - has[::-1].argmax(0)
    close = pd.DataFrame(p.close).ffill().to_numpy(copy=True); close[day > last] = np.nan
    gap = np.isfinite(close) & ~has
    op, volume = np.where(gap, close, p.open), np.where(gap, np.nan, p.volume)
    end = close[last, each]
    top = np.array([np.nanmax(close[max(0, i - setup["failed_days"] + 1):i + 1, j]) for j, i in enumerate(last)])
    failed = (last < T - 1) & (end < setup["failed_below"] * top)
    loss = np.zeros((T, N), np.float32); loss[last[failed] + 1, each[failed]] = setup["failed_loss"]
    worth = np.where(day > last, end * (1 - setup["failed_loss"] * failed), op)
    fill = lambda o: data.Panel(p.dates, list(range(N)), o, close, close, close, volume, p.cash, p.source)
    return Settled(fill(op), fill(worth), last, failed, loss)
def only(s, keep):
    cut = lambda p: data.Panel(p.dates, list(range(keep.sum())), p.open[:, keep], *[p.close[:, keep]] * 3, p.volume[:, keep], p.cash, p.source)
    return Settled(cut(s.panel), cut(s.exits), s.last[keep], s.failed[keep], s.long_loss[:, keep])
def join(numbers, releases):
    n = pd.DataFrame(numbers, columns=["name", "since", "cik"]); n["since"] = pd.to_datetime(n.since)
    n = n[n.cik > 0].sort_values(["name", "since"], kind="stable")
    n["until"] = n.groupby("name").since.shift(-1).fillna(pd.Timestamp("2100-01-01"))
    n.loc[~n.name.duplicated(), "since"] = pd.Timestamp("1900-01-01")
    x = n.merge(releases, on="cik")
    return x.loc[(x.time >= x.since) & (x.time < x.until), ["name", "time"]].assign(earnings=True)
def check(s, e, ranked, tickers, setup, rules, per):
    p = s.panel; year = p.dates.year; seen = ranked & e.visible; every = per["dev"] | per["val"]
    ends = {(t, year[i]) for t, i in zip(tickers, s.last) if i < len(year) - 1}
    found = [t for t, y in rules["known"].items() if (t, y) in ends]
    first, last = setup["ranks"]
    full = (ranked.sum(1) == last - first + 1)[every].mean()
    share = {q: float(np.mean(seen[m].sum(1) / np.maximum(ranked[m].sum(1), 1))) for q, m in per.items()}
    rate = {y: (e.earnings & seen)[year == y].sum() / max(seen[year == y].sum(1).mean(), 1) for y in np.unique(year[every])}
    size, times = np.abs(close_returns(p)), {}
    for q, m in per.items():
        a, b = (size[m][x[m]] for x in (seen & e.earnings, seen & ~e.earnings))
        times[q] = float(np.nanmean(a) / np.nanmean(b)) if len(a) and len(b) else 0.
    gone = np.flatnonzero(s.failed & ranked.any(0)); linked = e.visible[s.last[gone], gone].mean() if len(gone) else 0.
    low, high = rules["releases"]; both = lambda x, f: ", ".join(f"{q} {f(v)}" for q, v in x.items())
    return {f"A. known failed companies found: {len(found)} of {len(rules['known'])} ({' '.join(found)})": len(found) >= rules["known_least"],
            f"B. days with every rank filled: {full:.1%}": full >= rules["full_days"],
            f"C. ranked stocks with a release in the past year: {both(share, '{:.0%}'.format)}": min(share.values()) >= rules["seen"],
            f"D. releases a year per stock: {min(rate.values()):.1f} to {max(rate.values()):.1f}":
                low <= min(rate.values()) and max(rate.values()) <= high,
            f"E. moves on earnings days against other days: {both(times, '{:.1f} times'.format)}": min(times.values()) >= rules["move"],
            f"F. failed companies with a release in their last year: {linked:.0%} of {len(gone)}": linked >= rules["linked"]}
class Scored(NamedTuple):
    rows: list
    net: np.ndarray          # daily, with the default setting
    similar: dict
def score(s, releases, settings, ranks, cost_bps, borrow_bps, per):
    p = s.panel; market = np.nan_to_num(sg.average_liquid(p, ranks) - p.cash); rows, first = [], None
    for k in settings:
        r = run(p, sg.earnings_drift(p, **k, universe=ranks, table=releases), cost_bps, borrow_bps, long_loss=s.long_loss)
        rows.append({"params": k, **{q: {**stats.summary(r, m), **against(r.net[m], market[m])} for q, m in per.items()}})
        if first is None: first = r.net
    e = filings.events(p, releases); enter = np.zeros(p.open.shape, bool); enter[:-1] = np.isfinite(p.open[1:])
    ranked = sg.liquid(p, ranks) & enter; seen = ranked & e.visible
    similar = {q: matched(s.exits, sg.surprise(p, ranks), seen & e.earnings, seen & ~e.earnings, ranked, (1, 2, 3),
                          settings[0]["hold"], m) for q, m in per.items()}
    return Scored(rows, first, similar)
def study(p, tickers, numbers, releases, setup, rules, before, say):
    if p.dates[-1] > pd.Timestamp(data.PERIODS["val"][1]): raise ValueError("prices from the sealed years")
    s = settle(p, setup); known = len({j for j, _, c in numbers if c > 0})
    say(f"{len(tickers)} stocks on the list, {known} with a company number, {(s.last < len(p.dates) - 1).sum()} ended, "
        f"{s.failed.sum()} failed. {p.dates[0].date()} to {p.dates[-1].date()}")
    other, *costs = setup["comparison"]                    # stocks that neither part ever ranks only take up memory
    keep = sg.liquid(s.panel, (1, max(other, setup["ranks"][1]))).any(0) | np.isin(tickers, list(rules["known"]))
    place = np.cumsum(keep) - 1; s, p = only(s, keep), None
    tickers = [t for t, k in zip(tickers, keep) if k]
    releases = join([(place[j], day, c) for j, day, c in numbers if keep[j]], releases); p = s.panel
    per = {q: data.mask(p.dates, q) & (p.dates >= "2004-01-01") for q in ("dev", "val")}
    ranked, e = sg.liquid(p, setup["ranks"]), filings.events(p, releases)
    marks = lambda x: [say(f"  {'yes' if ok else 'NO ':4}{k}") for k, ok in x.items()]
    say("Data checks"); checks = check(s, e, ranked, tickers, setup, rules, per); marks(checks)
    if not all(checks.values()): say("STOP: the data are not good enough, so nothing was scored."); return
    main = score(s, releases, SETTINGS, setup["ranks"], setup["cost_bps"], setup["borrow_bps"], per)
    show = lambda x: ([say(line) for line in table(x.rows, per).splitlines()],
                      say(f"Profit per move over {SETTINGS[0]['hold']} days, same mix of sizes, before costs:"),
                      [say("  " + compared({q: v}, "earnings days", "other days")) for q, v in x.similar.items()])
    say(f"H9 on ranks {setup['ranks'][0]} to {setup['ranks'][1]}, {setup['cost_bps']} bp each way"); show(main)
    scored = per["dev"] | per["val"]; year = p.dates.year
    say("By year, net: " + " ".join(f"{y} {np.prod(1 + main.net[scored & (year == y)]) - 1:+.1%}" for y in np.unique(year[scored])))
    dev = [r["dev"]["sharpe_net"] for r in main.rows]; trials = list(before) + dev
    dsr = stats.deflated_sharpe(main.net[scored], trials, STUDY5_TRIES)
    passed = {**stats.gate(dev[0], main.rows[0]["val"]["sharpe_net"], dev[1:], dsr, trials, STUDY5_TRIES),
              **own_marks(main.rows[0], main.similar)}
    say("Pass marks"); marks(passed); say("Verdict: " + verdict(passed))
    say(f"For comparison only: ranks 1 to {other} at {costs[0]} bp each way"); show(score(s, releases, SETTINGS[:1], other, *costs, per))

class _Here:
    """In the lab these names are modules. Here everything is in one file."""
    def __getattr__(self, name): return globals()[name]
    def tried(self, *a): pass                  # the log of tries cannot see this run; they are counted by hand
    def mask(self, dates, period): return (dates >= PERIODS[period][0]) & (dates <= PERIODS[period][1])
data = filings = stats = sg = looks = _Here()

def _once(f):
    """Remember the answers for the latest panel, since the same ranks are asked for many times."""
    latest, kept = [None], {}
    def g(p, *a):
        if p is not latest[0]: latest[0] = p; kept.clear()
        if a not in kept: kept[a] = f(p, *a)
        return kept[a]
    return g
liquid, surprise, average_liquid = _once(liquid), _once(surprise), _once(average_liquid)


FIELDS = ["open", "close", "volume"]


class Study5(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2003, 1, 2); self.set_end_date(2020, 12, 31)       # later years are sealed
        self.set_cash(100000); self.settings.daily_precise_end_time = True
        self.universe_settings.resolution = Resolution.DAILY
        self.listed, self.tickers, self.numbers, self.known, self.parts = {}, {}, [], {}, []
        self.month = None
        self.releases = self.table()                       # first, so a blocked download shows at once
        self.add_universe(self.first_of_month)

    def table(self):
        rows = [line.split() for line in self.download(RELEASES).splitlines()]
        t = pd.DataFrame([(int(r[0]), x) for r in rows for x in r[1:]], columns=["cik", "time"])
        t["time"] = pd.to_datetime(t.time, format="%Y%m%d%H%M")
        if len(t) != RELEASED or t.time.max() > pd.Timestamp(PERIODS["val"][1] + " 23:59"):
            raise ValueError(f"the earnings table did not arrive whole: {len(t)} of {RELEASED} rows")
        return t

    def first_of_month(self, companies):
        first = next(iter(companies), None)
        if first is None: return Universe.UNCHANGED
        day = first.end_time.date() if first.end_time.hour else (first.end_time - timedelta(days=1)).date()
        if (day.year, day.month) == self.month: return Universe.UNCHANGED
        self.month = day.year, day.month
        for c in sorted((c for c in companies if c.has_fundamental_data), key=lambda c: -c.dollar_volume)[:SETUP["listed"]]:
            if c.symbol not in self.listed: self.listed[c.symbol] = len(self.listed), day
        for c in companies:
            if c.symbol not in self.listed: continue
            self.tickers[c.symbol] = c.symbol.value; number = self.number(c)
            if c.symbol not in self.known or number not in (0, self.known[c.symbol]):
                self.known[c.symbol] = number; self.numbers.append((self.listed[c.symbol][0], day, number))
        return Universe.UNCHANGED

    def number(self, company):
        text = company.company_reference.cik
        if text and str(text).isdigit(): return int(text)
        return 0 if self.known.get(company.symbol) else self.cik(company.symbol) or 0

    def collect(self):
        symbols = list(self.listed)
        for i in range(0, len(symbols), 250):
            some = symbols[i:i + 250]
            h = self.history(some, datetime.combine(min(self.listed[s][1] for s in some), time(23)), datetime.combine(self.end_date.date(), time(23)),
                             Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.ADJUSTED)
            if h.empty: continue
            (names, times), (a, b) = h.index.levels, h.index.codes
            who, joined = (np.array(x)[a] for x in zip(*((self.listed[s][0], np.datetime64(self.listed[s][1])) for s in names)))
            days = times.normalize().to_numpy()[b]; keep = days > joined
            self.parts.append((days[keep], who[keep], h[FIELDS].to_numpy(np.float64)[keep]))

    def on_end_of_algorithm(self):
        self.collect()
        days, who, x = (np.concatenate(a) for a in zip(*self.parts)); self.parts = []
        dates, row = np.unique(days, return_inverse=True)
        op, close, volume = (np.full((len(dates), len(self.listed)), np.nan) for _ in FIELDS)
        for k, field in enumerate((op, close, volume)): field[row, who] = x[:, k]
        op[~(op > 0)] = np.nan; close[~(close > 0)] = np.nan; op = np.where(np.isnan(op), close, op)
        del days, who, x, row
        p = Panel(pd.DatetimeIndex(dates), None, op, close, close, close, volume, np.zeros(len(dates)))
        for line in HEAD: self.log(line)
        study(p, [self.tickers[s] for s in self.listed], self.numbers, self.releases, SETUP, CHECKS, BEFORE, self.log)
