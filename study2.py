"""Study 2: does Corrective AI rescue the two ideas that work before costs? (rules: registry.STUDY2)"""
import json, warnings
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from alphalab import backtest as bt, corrective as ca, data, stats
from alphalab.registry import IDEAS
warnings.filterwarnings("ignore")
PRIMARIES = ("H3_reversal_5d", "H4_gap_reversal")


def overlay(p, name, on):
    """Re-run the primary with day t+1's bets multiplied by on[t] (so switching on and off pays its own costs)."""
    _, _, f, kw, bps, fill, _ = IDEAS[name]; w = f(p, **kw)
    if fill == "open_to_close":
        return bt.run_open_to_close(p, w * np.concatenate([[0], on[:-1]])[:, None], bps)
    return bt.run(p, w * on[:, None], bps, fill=fill)


def job(name, rule):
    warnings.filterwarnings("ignore")
    p = data.load("stocks"); base = overlay(p, name, np.ones(len(p.dates)))
    if rule == "primary": return base.net, 1.0, None
    X = ca.features(p, base)
    auc = None
    if rule == "dispersion": on = X.disp_20 > X.disp_20.rolling(252).median()
    elif rule == "recent_pnl": on = X.strat_60 > 0
    else:
        prob = ca.walk_forward(p.dates, X, base.net, shuffle_seed=None if rule == "ai" else int(rule[7:]))
        on = prob > .5
        from sklearn.metrics import roc_auc_score
        y = np.append(base.net[1:] > 0, False)
        auc = {per: roc_auc_score(y[m], prob[m]) for per in ("dev", "val") for m in [data.mask(p.dates, per) & np.isfinite(prob) & (np.arange(len(y)) < len(y) - 1)]}
    on = np.asarray(on, float)
    return overlay(p, name, on).net, on, auc


if __name__ == "__main__":
    rules = ["primary", "dispersion", "recent_pnl", "ai"] + [f"shuffle{i}" for i in range(5)]
    jobs = [(n, r) for n in PRIMARIES for r in rules]
    got = dict(zip(jobs, Parallel(n_jobs=6)(delayed(job)(*j) for j in jobs)))
    dates = data.load("etfs").dates; dates = data.load("stocks").dates
    per = {k: data.mask(dates, k) & (dates.year >= 2004) for k in ("dev", "val")}; out = {}
    for n in PRIMARIES:
        base = got[n, "primary"][0]; print(f"\n{n}   {'dev 2004-15':>12}{'val 2016-20':>13}{'days on (val)':>15}{'val gain, 90% interval':>28}{'AUC dev/val':>16}")
        for r in rules:
            net, on, auc = got[n, r]
            d, v = (stats.sharpe(net[per[k]]) for k in ("dev", "val"))
            share = 1.0 if r == "primary" else float(np.mean(on[np.flatnonzero(per["val"]) - 1]))
            lo, hi = (0, 0) if r == "primary" else ca.sharpe_gain_interval(net[per["val"]], base[per["val"]])
            out[f"{n}/{r}"] = dict(dev=d, val=v, share=share, lo=lo, hi=hi, auc=auc)
            print(f"  {r:14}{d:14.2f}{v:13.2f}{share:15.0%}{f'{lo:+.2f} to {hi:+.2f}':>28}{'' if not auc else '%.3f / %.3f' % (auc['dev'], auc['val']):>16}")
    json.dump(out, open("results/study2.json", "w"), indent=1)
