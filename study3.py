"""Study 3: do calm stocks beat wild ones for the same market risk? (rules: registry.STUDY3)
Run:  python study3.py"""
import json, warnings
import numpy as np
from joblib import Parallel, delayed
from alphalab import data, stats
from alphalab.registry import LATER_IDEAS
from alphalab.signals import average_liquid
from study1 import one, start
warnings.filterwarnings("ignore", message="Mean of empty slice")
NAME = "H7_calm_minus_wild"


def market(p, n=300):
    """The average liquid stock over cash, using the list of liquid stocks known the day before."""
    return np.nan_to_num(average_liquid(p, n) - p.cash)


def against(net, m):
    """Beta to m, and the yearly mean and Sharpe of what is left."""
    beta = np.cov(net, m)[0, 1] / m.var(ddof=1)
    left = net - beta * m
    s, interval = stats.sharpe_with_interval(left)
    return {"beta": float(beta), "left_per_year": float(left.mean() * stats.DAYS),
            "left_sharpe": s, "left_sharpe_90": interval}


if __name__ == "__main__":
    idea, p = LATER_IDEAS[NAME], data.load("stocks")
    settings = [idea.params] + [{**idea.params, **k} for k in idea.near]
    runs = Parallel(n_jobs=5)(delayed(one)(idea, k) for k in settings)
    scored = start(p)
    per = {k: data.mask(p.dates, k) & scored for k in ("dev", "val")}
    m = market(p)
    rows = [{"params": k, **{q: {**stats.summary(r, per[q]), **against(r.net[per[q]], m[per[q]])} for q in per}}
            for k, r in zip(settings, runs)]
    with open("results/study1.json") as file:
        trials = json.load(file)["trials"] + [r["dev"]["sharpe_net"] for r in rows]
    d, v = rows[0]["dev"], rows[0]["val"]
    dsr = stats.deflated_sharpe(runs[0].net[scored], trials)
    checks = {
        "1. dev Sharpe at least 0.5": d["sharpe_net"] >= .5,
        "2. val Sharpe at least 0.3": v["sharpe_net"] >= .3,
        "3. at least 70% of neighbours positive in dev": np.mean([r["dev"]["sharpe_net"] > 0 for r in rows[1:]]) >= .7,
        f"4. deflated Sharpe at least 0.95 (it is {dsr:.2f}, hurdle {stats.luck_hurdle(trials):.2f}, "
        f"{len(trials)} settings)": dsr >= .95,
        "5. beta between -0.2 and 0.2 in both periods": max(abs(d["beta"]), abs(v["beta"])) <= .2,
        "6. unexplained part positive in both periods": min(d["left_per_year"], v["left_per_year"]) > 0,
    }
    print(f"{NAME}: {idea.claim}\nMembership {idea.direction}: {idea.reason}\n")
    print(f"{'setting':36}period days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}{'net/yr':>8}{'worst fall':>12}"
          f"{'beta':>7}{'left/yr':>9}{'left Sharpe [90%]':>22}")
    for r in rows:
        for q in per:
            x = r[q]; label = str(r["params"]) if q == "dev" else ""
            print(f"{label:36}{q:6}{x['days']:5}{stats.format_sharpe(x['sharpe_gross'], x['sharpe_gross_90']):>22}"
                  f"{stats.format_sharpe(x['sharpe_net'], x['sharpe_net_90']):>22}{x['ann_net']:8.1%}{x['maxdd']:12.1%}"
                  f"{x['beta']:7.2f}{x['left_per_year']:9.1%}{stats.format_sharpe(x['left_sharpe'], x['left_sharpe_90']):>22}")
    net = runs[0].net
    print("\nDefault setting by year, net")
    for y in np.unique(p.dates.year[scored]):
        print(f"  {y} {np.prod(1 + net[scored & (p.dates.year == y)]) - 1:+.1%}")
    print("\nPass marks\n" + "\n".join(f"  {'yes' if ok else 'NO ':4}{k}" for k, ok in checks.items()))
    print("\nVerdict: " + ("PASS" if all(checks.values()) else "fail"))
    with open("results/study3.json", "w") as file:
        json.dump({"rows": rows, "trials": trials, "dsr": dsr, "checks": {k: bool(x) for k, x in checks.items()}}, file, indent=1)
