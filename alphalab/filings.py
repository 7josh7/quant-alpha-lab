"""Save the SEC filing history of every company in the stock file.
Run:  python -m alphalab.filings [TICKER ...]
The SEC asks automated visitors for a contact address. It is read from the SEC_CONTACT setting and never printed."""
import gzip, json, os, re, sys, time, urllib.request
from urllib.error import HTTPError
from . import data

FOLDER = data.CACHE / "sec"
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


if __name__ == "__main__":
    unknown = download(sys.argv[1:] or data.load("stocks").names)
    files = list(FOLDER.glob("CIK*.json"))
    print(f"{len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB. Not listed by the SEC: {unknown or 'none'}")
