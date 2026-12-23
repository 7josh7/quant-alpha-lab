"""Give LEAN a local copy of our adjusted stock prices.
Run: python quantconnect/rehearsal_data.py LEAN_DATA OUT    LEAN_DATA is the Data folder of a copy of github.com/QuantConnect/Lean.
"""
import datetime as dt, json, pathlib, shutil, sys, zipfile
import numpy as np, pandas as pd

# SecurityIdentifier.GenerateEquity packs OLE days, USA (1) and Equity (1). The option fields are zero.
FIRST = dt.date(1998, 1, 2)
DAYS = (FIRST - dt.date(1899, 12, 30)).days
ID = np.base_repr(DAYS * 10**14 + 1 * 100 + 1, 36)


def _decimal(values):
    """LEAN's ToDecimal reads digits and a point, so keep tiny prices out of scientific notation."""
    tiny = (values > 0) & (values < .0001)
    if not tiny.any(): return values
    text = values.astype(str)
    text[tiny] = np.char.rstrip(np.char.mod("%.18f", values[tiny]), "0")
    return text


def _bars(p):
    """Check the panel before creating any files and scale prices for the daily ZIPs."""
    present = ~np.isnan(p.close)
    prices = [np.rint(np.where(np.isnan(a), p.close, a) * 10000) for a in (p.open, p.high, p.low, p.close)]
    for field in prices:
        bad = np.flatnonzero(((field == 0) & present).any(axis=0))
        if bad.size: raise ValueError(f"{p.names[bad[0]]} has a price that rounds to zero")
    missing = np.flatnonzero((present & np.isnan(p.volume)).any(axis=0))
    if missing.size: raise ValueError(f"{p.names[missing[0]]} has a close but no volume")
    shares = np.rint(np.where(present, p.volume, 0)).astype(np.int64)
    return present, prices, shares


def write(p, cik, lean_data, out):
    """Write a new LEAN Data folder for the panel."""
    out, lean_data = pathlib.Path(out), pathlib.Path(lean_data)
    if out.exists(): raise FileExistsError(out)
    present, prices, shares = _bars(p)
    out.mkdir(parents=True)
    for folder in ("market-hours", "symbol-properties"):
        shutil.copytree(lean_data / folder, out / folder)
    tickers = np.array([name.upper().replace("-", ".") for name in p.names])
    sids = np.array([f"{ticker} {ID}" for ticker in tickers])
    rows = [f"{sid},,,,,{cik[name]}\n" for name, sid in zip(p.names, sids) if name in cik]
    (out / "symbol-properties/security-database.csv").write_text("".join(rows))

    usa = out / "equity/usa"
    for folder in ("map_files", "factor_files", "daily", "fundamental/coarse"):
        (usa / folder).mkdir(parents=True)
    dates = p.dates.strftime("%Y%m%d 00:00")
    for j, ticker in enumerate(tickers):
        key = ticker.lower()
        (usa / "map_files" / f"{key}.csv").write_text(f"{FIRST:%Y%m%d},{key},N\n20501231,{key},N\n")
        (usa / "factor_files" / f"{key}.csv").write_text(f"{FIRST:%Y%m%d},1,1,1\n20501231,1,1,0\n")

        keep = present[:, j]
        bars = pd.DataFrame(np.column_stack([a[keep, j] for a in prices]), index=dates[keep], dtype=np.int64)
        bars["volume"] = shares[keep, j]
        with zipfile.ZipFile(usa / "daily" / f"{key}.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            z.writestr(f"{key}.csv", bars.to_csv(header=False, lineterminator="\n"))

    for i, date in enumerate(p.dates.strftime("%Y%m%d")):
        keep = present[i]
        close, volume = p.close[i, keep], shares[i, keep]
        coarse = pd.DataFrame(dict(sid=sids[keep], ticker=tickers[keep], close=_decimal(close), volume=volume,
                                   dollars=_decimal(close * volume), fundamental=True, price_factor=1, split_factor=1))
        coarse.to_csv(usa / "fundamental/coarse" / f"{date}.csv", index=False, header=False)


def main():
    from alphalab import data, filings
    if len(sys.argv) != 3: sys.exit("Usage: python quantconnect/rehearsal_data.py LEAN_DATA OUT")
    records = json.loads((filings.FOLDER / "tickers.json").read_bytes())
    cik = {x["ticker"]: x["cik_str"] for x in records.values()}
    write(data.load("stocks"), cik, sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    main()
