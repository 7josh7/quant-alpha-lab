"""Earnings releases filed with the SEC through 2020, by SEC company number, so companies that failed are included.
As in filings.py, that is every 8-K with an earnings item and a time of day. Corrections (8-K/A) are left out.
Run:  python -m alphalab.releases    Rebuilds data/releases.txt from data/sec/bulk/submissions.zip, the SEC's bulk file:
https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"""
import json, struct, zipfile, zlib
import pandas as pd
from joblib import Parallel, delayed
from . import data, filings

BULK = filings.FOLDER / "bulk" / "submissions.zip"
TABLE = data.CACHE / "releases.txt"


def _read(path, entries):
    """Releases in some of the zip's files. Each entry is (company number, where it starts, packed size, method). It reads the zip
    by hand because every process that opened a million-file zip with `zipfile` would need its own large list of them."""
    found = []
    with open(path, "rb") as f:
        for cik, start, size, method in entries:
            f.seek(start); name, extra = struct.unpack("<26xHH", f.read(30))
            f.seek(name + extra, 1); body = f.read(size)
            if method: body = zlib.decompress(body, -15)
            if b'"8-K"' not in body: continue
            page = json.loads(body)
            t = filings.company_news(page["filings"]["recent"] if "filings" in page else page)
            found += [(cik, x) for x in t.time[t.earnings]]
    return found


def build(path=BULK, jobs=4):
    with zipfile.ZipFile(path) as z:
        entries = [(int(x.filename[3:13]), x.header_offset, x.compress_size, x.compress_type)
                   for x in z.infolist() if filings.NAME.fullmatch(x.filename)]
    n = 5000                                   # files per piece of work
    parts = Parallel(jobs)(delayed(_read)(path, entries[i:i + n]) for i in range(0, len(entries), n))
    t = pd.DataFrame([x for p in parts for x in p], columns=["cik", "time"])
    t["time"] = t.time.dt.floor("min")
    return t.drop_duplicates().sort_values(["cik", "time"]).reset_index(drop=True)


def save(t, path=TABLE):
    """One line per company: its number, then the New York time of each release as YYYYMMDDHHMM."""
    lines = [f"{cik} {' '.join(x)}\n" for cik, x in t.time.dt.strftime("%Y%m%d%H%M").groupby(t.cik)]
    path.write_text("".join(lines), newline="\n")


def load(path=TABLE):
    rows = [line.split() for line in path.read_text().splitlines()]
    t = pd.DataFrame([(int(r[0]), x) for r in rows for x in r[1:]], columns=["cik", "time"])
    t["time"] = pd.to_datetime(t.time, format="%Y%m%d%H%M")
    if (t.time.dt.normalize() > data.PERIODS["val"][1]).any(): raise ValueError(f"{path} extends into the holdout")
    return t


if __name__ == "__main__":
    t = build(); save(t)
    year = t.groupby(t.time.dt.year)
    print(f"{len(t)} releases by {t.cik.nunique()} companies, {TABLE.stat().st_size / 1e6:.1f} MB")
    print(pd.DataFrame({"companies": year.cik.nunique(), "releases": year.size()}).to_string())
