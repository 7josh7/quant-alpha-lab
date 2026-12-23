"""Study 4: fade moves without news (H8) and follow moves on earnings days (H9), as registered in alphalab/registry.py.
Run:  python study4.py    Writes results/study4.txt and .json when it is done."""
import builtins, json, sys, warnings
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from alphalab import data, filings, looks, signals as sg, stats
from alphalab.registry import NEWS_IDEAS, STUDY4_TRIES
from study1 import one
from study3 import against, market
warnings.filterwarnings("ignore", message="Mean of empty slice")


def check_tries():
    """Stop if more was tried by now than the 71 of the registration: 45 logged by others, 14 older ones and 12 of this study.
    Two of the 12 are sums done here in `matched`, which the log does not see."""
    others = looks.tries(lambda s: s != "study4.py")
    n = len(others) + 14 + max(10, len(looks.tries() - others)) + 2
    if n > STUDY4_TRIES: sys.exit(f"{n} tries by now, but study 4 was registered with {STUDY4_TRIES}. Register it again.")


def matched(p, move, ours, others, ok, edges, hold, period):
    """Average profit, in bp, of following `move` as the backtest does: from the next open to the open after `hold` days, over the
    average `ok` stock. Returns it for `ours`, for `others` with the mix of move sizes that `ours` has, and the 90% range of the
    difference, from redrawing whole quarters. Moves still held when the period ends are left out."""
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
        """Both averages when quarter i is drawn times[i] times."""
        n, s = np.tensordot(count, times, (1, 0)), np.tensordot(total, times, (1, 0))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(n[0] > 0, s / n * n[0] / n[0].sum(), 0).sum(1) * 1e4 if n[0].sum() else np.full(2, np.nan)
    draw = np.flatnonzero(count.sum((0, 2))); a, b = score(np.ones(shape[0]))
    if not len(draw): return a, b, np.nan, np.nan
    g = np.random.default_rng(0)
    gaps = [np.subtract(*score(np.bincount(g.choice(draw, len(draw)), minlength=shape[0]))) for _ in range(2000)]
    return a, b, *np.nanquantile(gaps, (.05, .95))


def own_marks(base, similar, every=None):
    """Marks 5 to 7: no market bet, and news is what matters, in both periods."""
    both = lambda f: all(f(q) for q in ("dev", "val"))
    marks = {"5. beta between -0.2 and 0.2 in both periods": both(lambda q: abs(base[q]["beta"]) <= .2),
             "6. earns more than moves of similar size of the other kind, in both periods": both(lambda q: similar[q][0] > similar[q][1])}
    if every: marks["7. net Sharpe above fading every move, in both periods"] = both(
        lambda q: base[q]["sharpe_net"] > every[q]["sharpe_net"])
    return marks


def table(rows, per):
    """The scores of each setting in each period, as text."""
    out = [f"{'setting':42}period days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}{'net/yr':>8}{'worst fall':>12}"
           f"{'beta':>7}{'break-even':>12}"]
    for r in rows:
        for q in per:
            x = r[q]; label = ", ".join(f"{k} {v}" for k, v in r["params"].items()) if q == "dev" else ""
            out.append(f"{label:42}{q:6}{x['days']:5}{stats.format_sharpe(x['sharpe_gross'], x['sharpe_gross_90']):>22}"
                       f"{stats.format_sharpe(x['sharpe_net'], x['sharpe_net_90']):>22}{x['ann_net']:8.1%}{x['maxdd']:12.1%}"
                       f"{x['beta']:7.2f}{x['breakeven_bps']:9.1f} bp")
    return "\n".join(out)


def verdict(checks):
    """Missing only mark 4, the luck hurdle, makes a lead."""
    missed = [k for k, ok in checks.items() if not ok]
    return "PASS" if not missed else "fail, but a lead" if all(k[0] == "4" for k in missed) else "fail"


def compared(similar, a, b):
    """What `matched` found in each period, as text."""
    return "; ".join(f"{q} {a} {x[0]:+.1f} bp, {b} {x[1]:+.1f} bp, difference {x[0] - x[1]:+.1f} [{x[2]:+.1f}, {x[3]:+.1f}]"
                     for q, x in similar.items())


if __name__ == "__main__":
    check_tries(); said = []
    def print(text): builtins.print(text); said.append(text)
    p = data.load("stocks"); m = market(p); e = filings.events(p, filings.load())
    per = {k: data.mask(p.dates, k) & (p.dates >= "2004-01-01") for k in ("dev", "val")}
    liquid = sg.liquid(p, 300)
    print("Of the 300 most traded stocks, share whose filings we can see: "
          + ", ".join(f"{q} {e.visible[per[q]][liquid[per[q]]].mean():.0%}" for q in per))
    print("Earnings releases among them: " + ", ".join(f"{q} {(e.earnings & liquid)[per[q]].sum()}" for q in per))
    with open("results/study1.json") as f, open("results/study3.json") as g:
        before = json.load(f)["trials"] + [r["dev"]["sharpe_net"] for r in json.load(g)["rows"]]
    known = liquid & e.visible; news = sg.recent_news(e, 5)
    kinds = {"H8_quiet_reversal": (-sg.stretch(p, 5, liquid), ~news, news, (0, 1, 2), 5, "quiet moves", "moves with news"),
             "H9_earnings_drift": (sg.surprise(p), e.earnings, ~e.earnings, (1, 2, 3), 40, "earnings days", "other days")}
    out = {}
    for name, idea in NEWS_IDEAS.items():
        settings = [idea.params] + [{**idea.params, **k} for k in idea.near]
        n = len(settings)
        if name.startswith("H8"): settings.append({**idea.params, "moves": "all"})
        runs = Parallel(n_jobs=6)(delayed(one)(idea, k) for k in settings)
        rows = [{"params": k, **{q: {**stats.summary(r, per[q]), **against(r.net[per[q]], m[per[q]])} for q in per}}
                for k, r in zip(settings, runs)]
        own, every = rows[:n], rows[n] if len(rows) > n else None
        move, ours, others, edges, hold, a, b = kinds[name]
        similar = {q: matched(p, move, known & ours, known & others, liquid, edges, hold, per[q]) for q in per}
        trials = before + [r["dev"]["sharpe_net"] for r in own]
        net, scored = runs[0].net, per["dev"] | per["val"]
        dsr = stats.deflated_sharpe(net[scored], trials, STUDY4_TRIES)
        checks = {**stats.gate(own[0]["dev"]["sharpe_net"], own[0]["val"]["sharpe_net"], [r["dev"]["sharpe_net"] for r in own[1:]],
                               dsr, trials, STUDY4_TRIES), **own_marks(own[0], similar, every)}
        print(f"\n{name}: {idea.claim}\nMembership {idea.direction}: {idea.reason}\n")
        print(table(rows, per))
        print(f"\nProfit per move over {hold} days, same mix of sizes, before costs: " + compared(similar, a, b))
        print("\nDefault setting by year, net: " + "  ".join(
            f"{y} {np.prod(1 + net[scored & (p.dates.year == y)]) - 1:+.1%}" for y in np.unique(p.dates.year[scored])))
        print("\nPass marks\n" + "\n".join(f"  {'yes' if ok else 'NO ':4}{k}" for k, ok in checks.items()))
        print("\nVerdict: " + verdict(checks))
        out[name] = {"rows": rows, "trials": trials, "tries": STUDY4_TRIES, "dsr": dsr, "similar": similar, "checks": {k: bool(x) for k, x in checks.items()}}
    with open("results/study4.json", "w") as f: json.dump(out, f, indent=1)
    with open("results/study4.txt", "w", encoding="utf-8") as f: f.write("\n".join(said) + "\n")
