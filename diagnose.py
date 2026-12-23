"""Why did H3 and H4 fail? Costs, decay, or flattering data. Dev and val only."""
import warnings
import numpy as np, pandas as pd
from alphalab import backtest as bt, data, signals as sg, stats
warnings.filterwarnings("ignore")
p = data.load("stocks"); yrs = np.asarray(p.dates.year)
g = bt.run_open_to_close(p, sg.gap_reversal(p), 0); r5 = bt.run(p, sg.reversal_multi(p), 0, 0)
on, idy = map(np.nan_to_num, bt.legs(p)); w = g.weights
print("GAP FADE, bp per day before costs / share of opens equal to the previous close or to the day's low/high")
same = np.isfinite(p.open) & (p.open == np.vstack([p.open[:1], p.close[:-1]])); ext = np.isfinite(p.open) & ((p.open == p.high) | (p.open == p.low)); n = np.isfinite(p.open)
print(f"{'years':>10}{'gap: total':>12}{'longs':>8}{'shorts':>8}{'Sharpe':>8}{'| rev5: bp':>12}{'Sharpe':>8}{'| open=prev close':>18}{'open=hi/lo':>12}")
for a, b in ((2001, 2003), (2004, 2006), (2007, 2009), (2010, 2012), (2013, 2015), (2016, 2018), (2019, 2020)):
    m = (yrs >= a) & (yrs <= b)
    L, S = (np.maximum(w, 0) * idy).sum(1), (np.minimum(w, 0) * idy).sum(1)
    print(f"{a}-{b:<5}{g.gross[m].mean()*1e4:12.1f}{L[m].mean()*1e4:8.1f}{S[m].mean()*1e4:8.1f}{stats.sharpe(g.gross[m]):8.2f}{r5.gross[m].mean()*1e4:12.1f}{stats.sharpe(r5.gross[m]):8.2f}{same[m].sum()/n[m].sum():18.1%}{ext[m].sum()/n[m].sum():12.1%}")
print("\nNet Sharpe at different one-way costs (dev / val)")
for c in (0, 1, 2, 3, 5, 10):
    o = [f"{c:3} bp"]
    for x in (g, r5):
        net = x.gross - x.turnover * c / 1e4
        o.append(" / ".join(f"{stats.sharpe(net[data.mask(p.dates, k) & (np.arange(len(yrs)) >= 280)]):5.2f}" for k in ("dev", "val")))
    print(f"{o[0]}   gap {o[1]}   rev5 {o[2]}")
e = data.load("etfs"); iv = pd.Series(bt.close_returns(e)[:, e.names.index("IVV")], e.dates)
ew = pd.Series(np.nanmean(bt.close_returns(p), 1), p.dates); j = pd.concat([ew, iv], axis=1).dropna()
print("\nSurvivorship check, 2007-06 to 2020-12: equal-weight today's members %.1f%%/yr, the actual S&P 500 fund (IVV) %.1f%%/yr" % tuple(j.mean() * 25200))
