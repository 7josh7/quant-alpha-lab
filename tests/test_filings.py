import io, json, os, pathlib, tempfile, unittest
from urllib.error import HTTPError, URLError
from unittest.mock import patch
import numpy as np, pandas as pd
from alphalab import data, filings


def site(extra=()):
    """A made-up SEC: company 7 has the ticker BF-B."""
    return {
        "https://www.sec.gov/files/company_tickers.json": {"0": {"cik_str": 7, "ticker": "BF-B", "title": "B"}},
        "https://data.sec.gov/submissions/CIK0000000007.json": {"filings": {"files": list(extra)}},
        "https://data.sec.gov/submissions/CIK0000000007-submissions-001.json": {"form": ["8-K"]},
    }


class Download(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.folder = pathlib.Path(tmp.name) / "sec"; self.asked = []

    def get(self, pages):
        def f(url):
            self.asked.append(url)
            return json.dumps(pages[url]).encode()
        return f

    def test_saves_each_company_once_and_reports_unknown_tickers(self):
        unknown = filings.download(["BF-B", "GONE"], self.folder, self.get(site()))
        self.assertEqual(unknown, ["GONE"])
        self.assertTrue((self.folder / "CIK0000000007.json").exists())
        self.assertEqual(len(self.asked), 2)
        filings.download(["BF-B", "GONE"], self.folder, self.get(site()))
        self.assertEqual(len(self.asked), 2)

    def test_fetches_old_files_but_none_that_start_after_2020(self):
        extra = [{"name": "CIK0000000007-submissions-001.json", "filingFrom": "2001-02-03"},
                 {"name": "CIK0000000007-submissions-002.json", "filingFrom": "2021-01-04"}]
        filings.download(["BF-B"], self.folder, self.get(site(extra)))
        self.assertTrue(self.asked[-1].endswith("submissions-001.json"))
        self.assertEqual(len(self.asked), 3)

    def test_a_stopped_run_continues_where_it_stopped(self):
        pages = site([{"name": "CIK0000000007-submissions-001.json", "filingFrom": "2001-02-03"}])
        old = pages.popitem()
        with self.assertRaises(KeyError): filings.download(["BF-B"], self.folder, self.get(pages))
        pages.update([old]); self.asked.clear()
        filings.download(["BF-B"], self.folder, self.get(pages))
        self.assertEqual(self.asked, [old[0]])

    def test_refuses_a_file_name_that_leaves_the_folder(self):
        with self.assertRaises(ValueError):
            filings.download(["BF-B"], self.folder, self.get(site([{"name": "../x.json", "filingFrom": "2001-02-03"}])))

    def test_no_request_without_a_contact(self):
        with patch.dict(os.environ, {"SEC_CONTACT": ""}), patch.object(filings, "saved_setting", return_value=""), \
             patch("urllib.request.urlopen") as web:
            with self.assertRaisesRegex(SystemExit, "SEC_CONTACT"): filings.fetch("https://data.sec.gov/x")
        web.assert_not_called()

    def answer(self, *replies):
        """Fetch one page while the web gives these replies in turn. Returns the page and the number of requests."""
        with patch.dict(os.environ, {"SEC_CONTACT": "someone"}), patch("time.sleep"), \
             patch("urllib.request.urlopen", side_effect=replies) as web:
            try: return filings.fetch("https://data.sec.gov/x"), web.call_count
            except OSError as e: return type(e), web.call_count

    def test_a_dropped_connection_is_tried_again_but_a_refusal_is_not(self):
        page = io.BytesIO(b"{}"); page.headers = {}
        self.assertEqual(self.answer(URLError("reset"), page), (b"{}", 2))
        self.assertEqual(self.answer(HTTPError("x", 403, "no", {}, None), page), (HTTPError, 1))
        self.assertEqual(self.answer(*[URLError("reset")] * 9), (URLError, 4))


class Events(unittest.TestCase):
    def test_table_keeps_timed_8ks_up_to_2020(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            def part(*rows): return dict(zip(("form", "acceptanceDateTime", "items"), map(list, zip(*rows))))
            old = part(("8-K", "2003-10-15T20:30:00.000Z", "7,12"), ("8-K", "2001-10-17T04:00:00.000Z", "5"),
                       ("8-K", "2001-01-17T05:00:00.000Z", "5"))
            new = part(("8-K", "2021-01-04T14:00:00.000Z", "8.01"), ("8-K", "2020-10-29T20:30:36.000Z", "2.02,9.01"),
                       ("10-Q", "2020-10-30T10:00:00.000Z", ""), ("8-K", "2020-08-13T12:00:00.000Z", "5.02"))
            (folder / "tickers.json").write_text(json.dumps({"0": {"cik_str": 7, "ticker": "A"}}))
            (folder / "CIK0000000007-submissions-001.json").write_text(json.dumps(old))
            (folder / "CIK0000000007.json").write_text(json.dumps({"filings": {"recent": new, "files": [
                {"name": "CIK0000000007-submissions-001.json", "filingFrom": "2001-01-17"},
                {"name": "CIK0000000007-submissions-002.json", "filingFrom": "2021-02-01"}]}}))
            t = filings.table(["A", "GONE"], folder)
        self.assertEqual(list(t.name), ["A"] * 3)
        self.assertEqual([str(x) for x in t.time], ["2003-10-15 16:30:00", "2020-08-13 08:00:00", "2020-10-29 16:30:36"])
        self.assertEqual(list(t.earnings), [True, False, True])

    def days(self, *rows, dates=("2019-07-02", "2019-07-03", "2019-07-05", "2019-07-08")):
        """The made-up market is closed on 4 July and at the weekend."""
        n = len(dates); x = np.ones((n, 2))
        p = data.Panel(pd.DatetimeIndex(dates), ["A", "B"], x, x, x, x, x, np.zeros(n))
        t = pd.DataFrame(rows, columns=["name", "time", "earnings"]); t["time"] = pd.to_datetime(t.time)
        return filings.events(p, t)

    def test_a_filing_counts_on_the_first_close_that_could_know_it(self):
        e = self.days(("A", "2019-07-02 15:59:59", False), ("B", "2019-07-02 16:00:00", True),
                      ("A", "2019-07-03 17:00:00", True), ("B", "2019-07-05 18:00:00", False), ("A", "2019-07-08 16:01:00", True))
        np.testing.assert_array_equal(e.news, [[1, 0], [0, 1], [1, 0], [0, 1]])
        np.testing.assert_array_equal(e.earnings, [[0, 0], [0, 1], [1, 0], [0, 0]])

    def test_a_stock_is_visible_for_a_year_after_each_filing(self):
        dates = ("2018-07-02", "2018-07-03", "2019-07-03", "2019-07-05")
        e = self.days(("A", "2018-07-03 09:00:00", False), dates=dates)
        np.testing.assert_array_equal(e.visible, [[0, 0], [1, 0], [1, 0], [0, 0]])

    def test_filings_from_before_the_prices_are_not_news_on_the_first_day(self):
        e = self.days(("A", "2019-06-28 09:00:00", True), ("B", "2019-07-01 17:00:00", True))
        np.testing.assert_array_equal(e.earnings[0], [0, 1])

    def test_load_refuses_filings_from_the_sealed_years(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(filings, "TABLE", pathlib.Path(tmp) / "t.npz"):
            with self.assertRaisesRegex(FileNotFoundError, "alphalab.filings"): filings.load()
            t = pd.DataFrame({"name": ["A"], "time": pd.to_datetime(["2020-12-31 17:00"]), "earnings": [True]})
            filings.save(t)
            pd.testing.assert_frame_equal(filings.load(), t, check_dtype=False)
            filings.save(t.assign(time=pd.Timestamp("2021-01-01 09:00")))
            with self.assertRaises(ValueError): filings.load()
