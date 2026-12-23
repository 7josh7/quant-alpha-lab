"""Load the price files already on this machine and cut them into periods.

Two data sets, with very different quality:
  ETFs    11 funds, adjusted close, 2007-06 to 2025-06. No survivorship problem worth the name.
  Stocks  503 names, adjusted OHLCV, 2000-01 to 2025-05. These are TODAY'S S&P 500 members, so every
          company that failed or was dropped is missing. Backtests on them are flattered.
"""
from __future__ import annotations
import dataclasses, datetime as dt, json, pathlib, sys
import numpy as np, pandas as pd
from . import looks

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "LCC-QWIM"
RATES = ROOT.parent / "numeraxial/data/raw/federal_reserve/feds200628.csv"
CACHE = ROOT / "data"

PERIODS = {                                   # fixed before any backtest was run
    "dev":     ("2000-01-01", "2015-12-31"),  # look as often as you like
    "val":     ("2016-01-01", "2020-12-31"),  # look once per idea
    "holdout": ("2021-01-01", "2025-12-31"),  # look once, ever (see open_holdout)
}
FIELDS = ("open", "high", "low", "close", "volume")
FIRST_TRADING_DAY = {"GOOG": "2014-04-03"}  # Earlier bars duplicate GOOGL.


@dataclasses.dataclass
class Panel:
    """Days x assets arrays. Row t holds what is known after the close of day t."""
    dates: pd.DatetimeIndex
    names: list
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    cash: np.ndarray          # daily return on cash
    source: str = ""          # which real prices these are; empty for made-up ones

    def until(self, end) -> "Panel":
        n = int(self.dates.searchsorted(pd.Timestamp(end), side="right"))
        return self.head(n)

    def head(self, n) -> "Panel":
        return Panel(self.dates[:n], self.names, *(getattr(self, f)[:n] for f in FIELDS), self.cash[:n], self.source)


def _cash(dates) -> np.ndarray:
    """1-year Treasury zero yield (Fed GSW curve), lagged a day, as a stand-in for the cash rate."""
    lines = RATES.read_text(encoding="utf-8").splitlines()
    skip = next(i for i, l in enumerate(lines) if l.startswith("Date,"))
    y = pd.read_csv(RATES, skiprows=skip, index_col=0, parse_dates=True, usecols=["Date", "SVENY01"])["SVENY01"]
    y = pd.to_numeric(y, errors="coerce").dropna()
    return (y.reindex(y.index.union(dates)).ffill().shift(1).reindex(dates).ffill().bfill() / 100 / 252).to_numpy()


def build() -> None:
    parts = []
    for f in ("sp500_2000_2009", "sp500_2010_2019", "sp500_2020_2025"):
        d = pd.read_csv(SRC / f"{f}.csv", header=[0, 1], index_col=0, low_memory=False)
        d = d[pd.to_datetime(d.index, errors="coerce").notna()].apply(pd.to_numeric, errors="coerce")
        d.index = pd.to_datetime(d.index)
        parts.append(d)
    d = pd.concat(parts).sort_index()
    d = d[~d.index.duplicated()]
    names = sorted(set(d.columns.get_level_values(0)))
    arr = {f: d.xs(f.capitalize(), axis=1, level=1).reindex(columns=names).to_numpy("float32") for f in FIELDS}
    np.savez(CACHE / "stocks.npz", dates=d.index.values, names=np.array(names), cash=_cash(d.index), **arr)
    e = pd.read_csv(SRC / "df_etf_adj.csv", index_col=0, parse_dates=True)
    np.savez(CACHE / "etfs.npz", dates=e.index.values, names=np.array(e.columns.tolist()), cash=_cash(e.index),
             close=e.to_numpy(float))
    split()


def split() -> None:
    for kind in ("stocks", "etfs"):
        with np.load(CACHE / f"{kind}.npz") as z:
            visible = z["dates"] <= np.datetime64(PERIODS["val"][1])
            np.savez(CACHE / f"{kind}_visible.npz", names=z["names"],
                     **{f: z[f][visible] for f in z.files if f != "names"})


def _load(kind, *, visible=True) -> Panel:
    path = CACHE / (f"{kind}_visible.npz" if visible else f"{kind}.npz")
    if visible and not path.exists():
        raise FileNotFoundError(f"{path} missing. Run python -m alphalab.data split")
    with np.load(path) as z:
        dates = pd.DatetimeIndex(z["dates"])
        if visible and (dates > PERIODS["val"][1]).any():
            raise ValueError(f"{path} extends into the holdout. Run python -m alphalab.data split")
        get = lambda f: z[f].astype(float) if f in z.files else np.full(z["close"].shape, np.nan)
        p = Panel(dates, z["names"].tolist(), *(get(f) for f in FIELDS), z["cash"],
                  kind if visible else f"{kind} with holdout")
    return _clean(p) if kind == "stocks" else p


def _clean(p: Panel) -> Panel:
    """Blank invalid bars and history before a share class traded.
    High, low and close are unknown at the open. These checks blank no valid opens
    in the visible stock file. Run the open check again when the file changes.
    """
    bad = ~((p.open > 0) & (p.close > 0) & (p.low > 0))
    tol = 1e-4
    bad |= (p.open > p.high * (1 + tol)) | (p.open < p.low * (1 - tol))
    bad |= (p.close > p.high * (1 + tol)) | (p.close < p.low * (1 - tol))
    for ticker, first in FIRST_TRADING_DAY.items():
        if ticker in p.names:
            bad[p.dates < first, p.names.index(ticker)] = True
    for f in FIELDS:
        getattr(p, f)[bad] = np.nan
    return p


def load(kind: str, upto: str = "val") -> Panel:
    """Data through the end of `upto`. The holdout is refused here on purpose."""
    if upto not in ("dev", "val"):
        raise PermissionError("Use open_holdout(): it records who looked, when and why.")
    looks.add(kind)
    return _load(kind).until(PERIODS[upto][1])


def open_holdout(kind: str, reason: str) -> Panel:
    """Return the full history and write the look down. Every look makes the holdout less of a holdout."""
    log = ROOT / "results" / "holdout_looks.json"
    past = json.loads(log.read_text()) if log.exists() else []
    past.append({"when": dt.datetime.now().isoformat(timespec="seconds"), "data": kind, "reason": reason})
    log.write_text(json.dumps(past, indent=1))
    looks.add(f"{kind} with holdout")
    return _load(kind, visible=False)


def mask(dates, period: str) -> np.ndarray:
    a, b = PERIODS[period]
    return np.asarray((dates >= a) & (dates <= b))


if __name__ == "__main__":
    if sys.argv[1:] == ["split"]:
        split()
        sys.exit()
    if sys.argv[1:]:
        sys.exit("Usage: python -m alphalab.data [split]")
    build()
    for k in ("stocks", "etfs"):
        p = load(k)
        print(k, p.close.shape, p.dates[0].date(), p.dates[-1].date(), "missing closes %.1f%%" % (100 * np.isnan(p.close).mean()))
