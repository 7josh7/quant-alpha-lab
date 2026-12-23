import io, json, os, pathlib, tempfile, unittest
from urllib.error import HTTPError, URLError
from unittest.mock import patch
from alphalab import filings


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
