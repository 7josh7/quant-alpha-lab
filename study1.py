"""Study 1: test the first six ideas on dev and validation data. Never touches the holdout.
Run:  python study1.py"""
import json, warnings
import numpy as np
from joblib import Parallel, delayed
from alphalab import backtest as bt, data, stats
from alphalab.registry import IDEAS
warnings.filterwarnings("ignore", message="Mean of empty slice")


def simulate(panel, idea, kw):
    w = idea.signal(panel, **kw)
    if idea.fill == "open_to_close": return bt.run_open_to_close(panel, w, idea.bps)
    return bt.run(panel, w, idea.bps, fill=idea.fill, excess=idea.excess)


def one(idea, kw):
    warnings.filterwarnings("ignore", message="Mean of empty slice")
    return simulate(data.load(idea.kind), idea, kw)


def start(panel):                       # skip the warm-up year so every idea is scored on the same days
    m = np.zeros(len(panel.dates), bool); m[280:] = True; return m


if __name__ == "__main__":
    panels = {k: data.load(k) for k in ("etfs", "stocks")}
    rows, series = [], {}
    jobs = [(idea, {**idea.params, **k}) for idea in IDEAS.values() for k in [idea.params] + idea.near]
    done = Parallel(n_jobs=6)(delayed(one)(idea, k) for idea, k in jobs)
    done = iter(done)
    for name, idea in IDEAS.items():
        p = panels[idea.kind]
        for i, k in enumerate([idea.params] + idea.near):
            r = next(done)
            for per in ("dev", "val"):
                rows.append({"idea": name, "params": {**idea.params, **k}, "default": i == 0, "period": per,
                             **stats.summary(r, data.mask(p.dates, per) & start(p))})
            if i == 0: series[name] = (r, start(p))
    trials = [r["sharpe_net"] for r in rows if r["period"] == "dev"]
    print(f"{len(trials)} settings tried; best Sharpe expected from luck alone: {stats.luck_hurdle(trials):.2f}\n")
    print("The 2025 S&P 500 list omits failures, buyouts and other exits. It includes firms before they joined.")
    print("The line below each idea gives our judgment of the likely effect across its settings.\n")
    print(f"{'idea':18}period  days{'gross Sharpe [90%]':>22}{'net Sharpe [90%]':>22}"
          f"{'t':>7}{'turn/day':>10}{'breakeven bp':>14}{'near>0':>8}{'DSR':>6}  gate")
    out, bias = {}, {}
    for name, idea in IDEAS.items():
        g = lambda per, d: [r for r in rows if r["idea"] == name and r["period"] == per and r["default"] == d]
        d, v = g("dev", True)[0], g("val", True)[0]
        near = np.mean([r["sharpe_net"] > 0 for r in g("dev", False)])
        r, m = series[name]; dsr = stats.deflated_sharpe(r.net[m], trials)
        ok = d["sharpe_net"] >= .5 and v["sharpe_net"] >= .3 and near >= .7 and dsr >= .95
        out[name] = {"pass": bool(ok), "dsr": dsr, "neighbours_positive": near}
        gate = f"{near:8.0%}{dsr:6.2f}  {'PASS' if ok else 'fail'}"
        for row in (d, v):
            gross = stats.format_sharpe(row["sharpe_gross"], row["sharpe_gross_90"])
            net = stats.format_sharpe(row["sharpe_net"], row["sharpe_net_90"])
            print(f"{name:18}{row['period']:6}{row['days']:6}{gross:>22}{net:>22}"
                  f"{row['t']:7.2f}{row['turnover_day']:10.2f}{row['breakeven_bps']:14.1f}"
                  f"{gate if row is d else ''}")
        print(f"  {idea.direction:10}{idea.reason}")
        bias[name] = {"direction": idea.direction, "reason": idea.reason}
    print("\nNeighbouring settings, net Sharpe [90%] and scored days")
    print(f"  {'idea':18}{'params':30}{'dev days':>10}{'dev net [90%]':>22}{'val days':>10}{'val net [90%]':>22}")
    for r in rows:
        if r["period"] == "dev" and not r["default"]:
            v = next(x for x in rows if x["idea"] == r["idea"] and x["period"] == "val" and x["params"] == r["params"])
            dev = stats.format_sharpe(r["sharpe_net"], r["sharpe_net_90"])
            val = stats.format_sharpe(v["sharpe_net"], v["sharpe_net_90"])
            print(f"  {r['idea']:18}{str(r['params']):30}{r['days']:10}{dev:>22}{v['days']:10}{val:>22}")
    report = {"rows": rows, "gate": out, "trials": trials, "membership_bias": bias}
    with open("results/study1.json", "w") as file:
        json.dump(report, file, indent=1)
