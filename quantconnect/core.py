"""Study 5 without QuantConnect: settle the stocks that vanish, check the data, score H9 (rules: STUDY5 in alphalab/registry.py).
`build.py` copies this, and the parts of the lab it uses, into the one file that runs there."""
from typing import NamedTuple
import numpy as np, pandas as pd
from alphalab import data, filings, signals as sg, stats
from alphalab.backtest import close_returns, run
from alphalab.registry import NEWS_IDEAS, STUDY5_TRIES
from study3 import against
from study4 import compared, matched, own_marks, table, verdict

_H9 = NEWS_IDEAS["H9_earnings_drift"]
SETTINGS = [_H9.params] + [{**_H9.params, **k} for k in _H9.near]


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
    """The same with only some of the stocks."""
    cut = lambda p: data.Panel(p.dates, list(range(keep.sum())), p.open[:, keep], *[p.close[:, keep]] * 3, p.volume[:, keep], p.cash, p.source)
    return Settled(cut(s.panel), cut(s.exits), s.last[keep], s.failed[keep], s.long_loss[:, keep])


def join(numbers, releases):
    """The releases of each stock, by its column. `numbers` holds (column, day, company number), a row for each change, 0 for unknown.
    A number counts from its day until the next one's, and the first known one from the start."""
    n = pd.DataFrame(numbers, columns=["name", "since", "cik"]); n["since"] = pd.to_datetime(n.since)
    n = n[n.cik > 0].sort_values(["name", "since"], kind="stable")
    n["until"] = n.groupby("name").since.shift(-1).fillna(pd.Timestamp("2100-01-01"))
    n.loc[~n.name.duplicated(), "since"] = pd.Timestamp("1900-01-01")
    x = n.merge(releases, on="cik")
    return x.loc[(x.time >= x.since) & (x.time < x.until), ["name", "time"]].assign(earnings=True)


def check(s, e, ranked, tickers, setup, rules, per):
    """The registered data checks: what each found, and whether it is good enough. No profit is computed here."""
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
    """The whole study. `before` are the dev Sharpes of studies 1 and 3. `say` prints one line."""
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
