"""Save the SEC filing history of every company in the stock file.
Run:  python -m alphalab.filings [TICKER ...]
The SEC asks automated visitors for a contact address. It is read from the SEC_CONTACT setting and never printed."""
import gzip, json, os, re, sys, time, urllib.request
from typing import NamedTuple
from urllib.error import HTTPError
import numpy as np, pandas as pd
from . import data

FOLDER = data.CACHE / "sec"
TABLE = data.CACHE / "filings_visible.npz"
TICKERS = "https://www.sec.gov/files/company_tickers.json"
HISTORY = "https://data.sec.gov/submissions/"
PAUSE = .25                                   # seconds; the SEC allows 10 requests a second
NAME = re.compile(r"CIK\d{10}(-submissions-\d+)?\.json")


def saved_setting():
    """The value stored with `setx`, which programs already running do not see in their environment."""
    if sys.platform != "win32": return ""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            return winreg.QueryValueEx(key, "SEC_CONTACT")[0]
    except FileNotFoundError:
        return ""


def fetch(url):
    contact = os.environ.get("SEC_CONTACT") or saved_setting()
    if not contact: sys.exit("Set SEC_CONTACT to the address the SEC may write to, then run this again.")
    ask = urllib.request.Request(url, headers={"User-Agent": f"personal research {contact}", "Accept-Encoding": "gzip"})
    for wait in (5, 20, 60, None):             # seconds to wait after a dropped connection
        time.sleep(PAUSE)
        try:
            with urllib.request.urlopen(ask, timeout=60) as r:
                body = r.read()
                return gzip.decompress(body) if r.headers.get("Content-Encoding") == "gzip" else body
        except HTTPError: raise                # the SEC said no, so stop
        except OSError:
            if wait is None: raise
            time.sleep(wait)


def download(names, folder=FOLDER, get=fetch):
    """Save what is missing and return the tickers the SEC does not list."""
    folder.mkdir(parents=True, exist_ok=True)

    def saved(name, url):
        path = folder / name
        if not path.exists():
            body = get(url); json.loads(body)      # an error page must not be saved as data
            part = path.with_suffix(".part"); part.write_bytes(body); part.replace(path)
        return json.loads(path.read_bytes())

    cik = {x["ticker"]: x["cik_str"] for x in saved("tickers.json", TICKERS).values()}
    for number in sorted({cik[n] for n in names if n in cik}):
        main = f"CIK{number:010d}.json"
        for old in saved(main, HISTORY + main)["filings"]["files"]:
            if not NAME.fullmatch(old["name"]): raise ValueError(f"odd file name in {main}")
            if old["filingFrom"] <= data.PERIODS["val"][1]: saved(old["name"], HISTORY + old["name"])
    return [n for n in names if n not in cik]


def company_news(part):
    """The 8-Ks (company news) up to 2020 in one SEC list of filings that carry a time of day, in New York time."""
    t = pd.DataFrame({k: part[k] for k in ("form", "acceptanceDateTime", "items")}); t = t[t.form == "8-K"]
    t["time"] = pd.to_datetime(t.acceptanceDateTime, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    t["earnings"] = [bool({"2.02", "12"} & set(x.split(","))) for x in t["items"]]     # 12 was the code until 2004
    return t[(t.time != t.time.dt.normalize()) & (t.time < pd.Timestamp(data.PERIODS["val"][1]) + pd.Timedelta(days=1))]


def table(names, folder=FOLDER):
    """The `company_news` of the named stocks."""
    read = lambda name: json.loads((folder / name).read_bytes())
    cik, end = {x["ticker"]: x["cik_str"] for x in read("tickers.json").values()}, data.PERIODS["val"][1]
    parts = []
    for n in names:
        if n not in cik: continue
        h = read(f"CIK{cik[n]:010d}.json")["filings"]
        for part in [h["recent"]] + [read(x["name"]) for x in h["files"] if x["filingFrom"] <= end]:
            parts.append(company_news(part).assign(name=n))
    t = pd.concat(parts)
    return t.sort_values(["name", "time"])[["name", "time", "earnings"]].reset_index(drop=True)


def save(t):
    np.savez(TABLE, name=t.name.to_numpy(str), time=t.time.to_numpy("datetime64[s]"), earnings=t.earnings.to_numpy(bool))


def load():
    if not TABLE.exists(): raise FileNotFoundError(f"{TABLE} missing. Run python -m alphalab.filings")
    with np.load(TABLE) as z: t = pd.DataFrame({k: z[k] for k in ("name", "time", "earnings")})
    if (t.time.dt.normalize() > data.PERIODS["val"][1]).any(): raise ValueError(f"{TABLE} extends into the holdout")
    return t


class Events(NamedTuple):
    """Days x stocks, true when known by that day's close."""
    news: np.ndarray
    earnings: np.ndarray
    visible: np.ndarray    # filed something in the past 365 days, so silence means no news


def events(p, t):
    """Put each filing on the first trading day whose 4 pm close came after it."""
    t = t[t.name.isin(p.names)]
    day = t.time.dt.normalize() + pd.to_timedelta((t.time.dt.hour >= 16).astype(int), unit="D")
    t, day = t[day >= p.dates[0]], day[day >= p.dates[0]]
    row, col = p.dates.searchsorted(day), pd.Index(p.names).get_indexer(t.name)
    def mark(keep):
        x = np.zeros((len(p.dates), len(p.names)), bool); keep = keep & (row < len(x))
        x[row[keep], col[keep]] = True
        return x
    news = mark(np.ones(len(t), bool))
    today = p.dates.to_numpy("datetime64[D]").astype(float)[:, None]
    last = np.maximum.accumulate(np.where(news, today, -np.inf))
    return Events(news, mark(t.earnings.to_numpy(bool)), today - last <= 365)


if __name__ == "__main__":
    names = data.load("stocks").names
    unknown = download(sys.argv[1:] or names)
    files = list(FOLDER.glob("CIK*.json"))
    print(f"{len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB. Not listed by the SEC: {unknown or 'none'}")
    if not sys.argv[1:]:
        t = table(names); save(t)
        print(f"{len(t)} news filings by {t.name.nunique()} stocks, {t.earnings.sum()} of them earnings, {t.time.min()} to {t.time.max()}")
