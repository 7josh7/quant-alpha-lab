"""Why did H3 and H4 fail? Costs, decay, or flattering data. Dev and val only."""
import warnings
import numpy as np, pandas as pd
from alphalab import backtest as bt, data, signals as sg, stats
warnings.filterwarnings("ignore")
p = data.load("stocks"); yrs = np.asarray(p.dates.year)
g = bt.run_open_to_close(p, sg.gap_reversal(p), 0); r5 = bt.run(p, sg.reversal_multi(p), 0)
on, idy = map(np.nan_to_num, bt.legs(p)); w = g.weights
print("GAP FADE, bp per day before costs / share of opens equal to the previous close or to the day's low/high")
same = np.isfinite(p.open) & (p.open == np.vstack([p.open[:1], p.close[:-1]])); ext = np.isfinite(p.open) & ((p.open == p.high) | (p.open == p.low)); n = np.isfinite(p.open)
print(f"{'years':>10}{'days':>6}{'gap bp':>8}{'longs':>8}{'shorts':>8}{'Sharpe [90%]':>22}"
      f"{'rev5 bp':>10}{'Sharpe [90%]':>22}{'open=prev close':>17}{'open=hi/lo':>12}")
for a, b in ((2001, 2003), (2004, 2006), (2007, 2009), (2010, 2012), (2013, 2015), (2016, 2018), (2019, 2020)):
    m = (yrs >= a) & (yrs <= b)
    L, S = (np.maximum(w, 0) * idy).sum(1), (np.minimum(w, 0) * idy).sum(1)
    print(f" {a}-{b}{m.sum():6}{g.gross[m].mean()*1e4:8.1f}{L[m].mean()*1e4:8.1f}{S[m].mean()*1e4:8.1f}"
          f"{stats.sharpe_text(g.gross[m]):>22}{r5.gross[m].mean()*1e4:10.1f}{stats.sharpe_text(r5.gross[m]):>22}"
          f"{same[m].sum()/n[m].sum():17.1%}{ext[m].sum()/n[m].sum():12.1%}")
print("\nNet Sharpe [90%] at different one-way costs")
dev, val = (data.mask(p.dates, k) & (np.arange(len(yrs)) >= 280) for k in ("dev", "val"))
print(f"cost bp  idea     dev ({dev.sum()} days)       val ({val.sum()} days)")
for c in (0, 1, 2, 3, 5, 10):
    for name, x in (("gap", g), ("rev5", r5)):
        net = x.gross - (x.traded * c / 1e4 + x.borrow)
        print(f"{c:7}  {name:4}{stats.sharpe_text(net[dev]):>22}{stats.sharpe_text(net[val]):>22}")
e = data.load("etfs"); iv = pd.Series(bt.close_returns(e)[:, e.names.index("IVV")], e.dates)
ew = pd.Series(np.nanmean(bt.close_returns(p), 1), p.dates); j = pd.concat([ew, iv], axis=1).dropna()
print("\nSurvivorship check, 2007-06 to 2020-12: equal-weight today's members %.1f%%/yr, the actual S&P 500 fund (IVV) %.1f%%/yr" % tuple(j.mean() * 25200))
