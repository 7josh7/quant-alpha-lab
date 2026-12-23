"""Is the gap-fade edge real, or a product of bad opening prices and concentrated bets? Dev and val only."""
import warnings
import numpy as np
from alphalab import backtest as bt, data, signals as sg, stats
warnings.filterwarnings("ignore")
p = data.load("stocks"); yrs = np.asarray(p.dates.year)
w = sg.gap_reversal(p); on, idy = map(np.nan_to_num, bt.legs(p)); pnl = w * idy
names = (w != 0).sum(1); big = np.abs(w).max(1)
at_ext = ((w > 0) & (p.open <= p.low * 1.00001)) | ((w < 0) & (p.open >= p.high * .99999))   # filled at the day's best possible price
eq = np.where(w != 0, np.sign(w), 0.); L, S = (eq > 0).sum(1, keepdims=True), (eq < 0).sum(1, keepdims=True)
eq = np.where(eq > 0, .5 / np.maximum(L, 1), np.where(eq < 0, -.5 / np.maximum(S, 1), 0))
wide = np.where((L >= 10) & (S >= 10), eq, 0)
print("Gross results. Equal weight uses only days with 10+ names a side.")
print(f"{'year':>5}{'days':>6}{'bp/day':>8}{'median':>8}{'Sharpe [90%]':>22}{'names':>7}{'max bet':>9}"
      f"{'best-fill P&L':>15}  |  equal wt days{'bp/day':>8}{'Sharpe [90%]':>24}")
for y in range(2001, 2021):
    m = yrs == y; g = pnl.sum(1)[m]; e = (wide * idy).sum(1)[m]; used = np.abs(wide).sum(1)[m] > 0
    print(f"{y:5}{len(g):6}{g.mean()*1e4:8.1f}{np.median(g)*1e4:8.1f}{stats.sharpe_text(g):>22}"
          f"{np.median(names[m]):7.0f}{np.median(big[m]):9.0%}{(pnl*at_ext).sum(1)[m].sum()/g.sum():15.0%}"
          f"  |  {used.sum():13}{e[used].mean()*1e4:8.1f}{stats.sharpe_text(e[used]):>24}")
n = np.isfinite(p.open)
print("Note: a trade filled at the day's best price is a winner by construction, so a high share there is a warning, not proof of bad data.")
print("\nDays per year when over half of all stocks have open == previous close (stale opens):")
stale = ((p.open == np.vstack([p.open[:1], p.close[:-1]])) & n).sum(1) / np.maximum(n.sum(1), 1)
print({int(y): int((stale[yrs == y] > .5).sum()) for y in np.unique(yrs)})
for k in ("dev", "val"):
    m = data.mask(p.dates, k) & (np.arange(len(yrs)) >= 280); r = bt.run_open_to_close(p, wide, 5)
    print(f"{k} ({m.sum()} days) equal weight, 10+ a side, Sharpe [90%] "
          f"net at 5bp {stats.sharpe_text(r.net[m])}, gross {stats.sharpe_text(r.gross[m])}")
