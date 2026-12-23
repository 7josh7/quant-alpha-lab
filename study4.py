"""Study 4: fade moves without news (H8) and follow moves on earnings days (H9), as registered in alphalab/registry.py.
Run:  python study4.py > results/study4.txt"""
import json, sys, warnings
import numpy as np
from joblib import Parallel, delayed
from alphalab import data, filings, looks, signals as sg, stats
from alphalab.registry import NEWS_IDEAS, STUDY4_TRIES
from study1 import one
from study3 import against, market
warnings.filterwarnings("ignore", message="Mean of empty slice")


def check_tries():
    """The luck hurdle was registered with 45 logged tries, 14 older ones and 12 of this study. Stop if there are more now."""
    n = len({tuple(r[2:]) for r in looks.rows() if r[3] and r[1] != "study4.py"}) + 14 + 12
    if n > STUDY4_TRIES: sys.exit(f"{n} tries by now, but study 4 was registered with {STUDY4_TRIES}. Register it again.")


def matched(p, move, ours, others, ok, edges, hold, period):
    """Average profit, in bp, of following `move` from the next open for `hold` days, over the average `ok` stock.
    Returns it for `ours` and for `others`, both with the mix of move sizes that `ours` has."""
    later = np.full_like(p.close, np.nan)
    later[:-hold] = p.close[hold:] / p.open[1:len(p.close) - hold + 1] - 1
    later -= np.nanmean(np.where(ok, later, np.nan), axis=1, keepdims=True)
    size, seen = np.digitize(np.abs(move), edges), period[:, None] & np.isfinite(later) & np.isfinite(move)
    out = np.zeros(2); total = (ours & seen & (size > 0)).sum()
    for k in range(1, len(edges) + 1):
        a, b = (seen & x & (size == k) for x in (ours, others))
        if a.any(): out += a.sum() / total * np.array([(np.sign(move) * later)[x].mean() for x in (a, b)])
    return tuple(out * 1e4)


def own_marks(base, similar, every=None):
    """Marks 5 to 7: no market bet, and news is what matters, in both periods."""
    both = lambda f: all(f(q) for q in ("dev", "val"))
    marks = {"5. beta between -0.2 and 0.2 in both periods": both(lambda q: abs(base[q]["beta"]) <= .2),
             "6. earns more than moves of similar size of the other kind, in both periods": both(lambda q: similar[q][0] > similar[q][1])}
    if every: marks["7. net Sharpe above fading every move, in both periods"] = both(
        lambda q: base[q]["sharpe_net"] > every[q]["sharpe_net"])
    return marks


if __name__ == "__main__":
    check_tries()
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
        print(f"{'setting':42}period days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}{'net/yr':>8}{'worst fall':>12}"
              f"{'beta':>7}{'break-even':>12}")
        for r in rows:
            for q in per:
                x = r[q]; label = ", ".join(f"{k} {v}" for k, v in r["params"].items()) if q == "dev" else ""
                print(f"{label:42}{q:6}{x['days']:5}{stats.format_sharpe(x['sharpe_gross'], x['sharpe_gross_90']):>22}"
                      f"{stats.format_sharpe(x['sharpe_net'], x['sharpe_net_90']):>22}{x['ann_net']:8.1%}{x['maxdd']:12.1%}"
                      f"{x['beta']:7.2f}{x['breakeven_bps']:9.1f} bp")
        print(f"\nProfit per move over {hold} days, same mix of sizes, before costs: " + "; ".join(
            f"{q} {a} {similar[q][0]:+.1f} bp, {b} {similar[q][1]:+.1f} bp" for q in per))
        print("\nDefault setting by year, net: " + "  ".join(
            f"{y} {np.prod(1 + net[scored & (p.dates.year == y)]) - 1:+.1%}" for y in np.unique(p.dates.year[scored])))
        print("\nPass marks\n" + "\n".join(f"  {'yes' if ok else 'NO ':4}{k}" for k, ok in checks.items()))
        missed = [k for k, ok in checks.items() if not ok]
        print("\nVerdict: " + ("PASS" if not missed else "fail, but a lead" if all(k[0] == "4" for k in missed) else "fail"))
        out[name] = {"rows": rows, "trials": trials, "tries": STUDY4_TRIES, "dsr": dsr, "similar": similar, "checks": {k: bool(x) for k, x in checks.items()}}
    with open("results/study4.json", "w") as f: json.dump(out, f, indent=1)
