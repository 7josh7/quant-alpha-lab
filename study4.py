"""Study 4: fade moves without news (H8) and follow moves on earnings days (H9), as registered in alphalab/registry.py.
Run:  python study4.py > results/study4.txt"""
import json, warnings
import numpy as np
from joblib import Parallel, delayed
from alphalab import data, filings, signals, stats
from alphalab.registry import NEWS_IDEAS, STUDY4_TRIES
from study1 import one
from study3 import against, market
warnings.filterwarnings("ignore")
RIVALS = {"H8_quiet_reversal": ("all", "news"), "H9_earnings_drift": ("other",)}


def own_marks(name, base, rivals):
    """Marks 5 and 6: no market bet, and news is what matters, in both periods."""
    beats = lambda kind, sharpe: all(base[q][sharpe] > rivals[kind][q][sharpe] for q in ("dev", "val"))
    marks = {"5. beta between -0.2 and 0.2 in both periods": all(abs(base[q]["beta"]) <= .2 for q in ("dev", "val"))}
    if name.startswith("H8"):
        return {**marks, "6a. beats fading all moves, net, in both periods": beats("all", "sharpe_net"),
                "6b. beats fading moves with news, gross, in both periods": beats("news", "sharpe_gross")}
    return {**marks, "6. beats equally large moves on other days, gross, in both periods": beats("other", "sharpe_gross")}


if __name__ == "__main__":
    p = data.load("stocks"); m = market(p); e = filings.events(p, filings.load())
    per = {k: data.mask(p.dates, k) & (p.dates >= "2004-01-01") for k in ("dev", "val")}
    liquid = signals.liquid(p, 300)
    print("Of the 300 most traded stocks, share whose filings we can see: "
          + ", ".join(f"{q} {e.visible[per[q]][liquid[per[q]]].mean():.0%}" for q in per))
    print("Earnings releases among them: " + ", ".join(f"{q} {(e.earnings & liquid)[per[q]].sum()}" for q in per))
    with open("results/study1.json") as f, open("results/study3.json") as g:
        before = json.load(f)["trials"] + [r["dev"]["sharpe_net"] for r in json.load(g)["rows"]]
    out = {}
    for name, idea in NEWS_IDEAS.items():
        settings = [idea.params] + [{**idea.params, **k} for k in idea.near] + [{**idea.params, "moves": k} for k in RIVALS[name]]
        runs = Parallel(n_jobs=6)(delayed(one)(idea, k) for k in settings)
        rows = [{"params": k, **{q: {**stats.summary(r, per[q]), **against(r.net[per[q]], m[per[q]])} for q in per}}
                for k, r in zip(settings, runs)]
        n = 1 + len(idea.near); own, rivals = rows[:n], dict(zip(RIVALS[name], rows[n:]))
        trials = before + [r["dev"]["sharpe_net"] for r in own]
        net, scored = runs[0].net, per["dev"] | per["val"]
        dsr = stats.deflated_sharpe(net[scored], trials, STUDY4_TRIES)
        checks = {**stats.gate(own[0]["dev"]["sharpe_net"], own[0]["val"]["sharpe_net"], [r["dev"]["sharpe_net"] for r in own[1:]],
                               dsr, trials, STUDY4_TRIES), **own_marks(name, own[0], rivals)}
        print(f"\n{name}: {idea.claim}\nMembership {idea.direction}: {idea.reason}\n")
        print(f"{'setting':42}period days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}{'net/yr':>8}{'worst fall':>12}"
              f"{'beta':>7}{'break-even':>12}")
        for r in rows:
            for q in per:
                x = r[q]; label = ", ".join(f"{k} {v}" for k, v in r["params"].items()) if q == "dev" else ""
                print(f"{label:42}{q:6}{x['days']:5}{stats.format_sharpe(x['sharpe_gross'], x['sharpe_gross_90']):>22}"
                      f"{stats.format_sharpe(x['sharpe_net'], x['sharpe_net_90']):>22}{x['ann_net']:8.1%}{x['maxdd']:12.1%}"
                      f"{x['beta']:7.2f}{x['breakeven_bps']:9.1f} bp")
        print("\nDefault setting by year, net: " + "  ".join(
            f"{y} {np.prod(1 + net[scored & (p.dates.year == y)]) - 1:+.1%}" for y in np.unique(p.dates.year[scored])))
        print("\nPass marks\n" + "\n".join(f"  {'yes' if ok else 'NO ':4}{k}" for k, ok in checks.items()))
        print("\nVerdict: " + ("PASS" if all(checks.values()) else "fail"))
        out[name] = {"rows": rows, "trials": trials, "tries": STUDY4_TRIES, "dsr": dsr, "checks": {k: bool(x) for k, x in checks.items()}}
    with open("results/study4.json", "w") as f: json.dump(out, f, indent=1)
