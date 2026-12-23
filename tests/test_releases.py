import json, pathlib, tempfile, unittest, zipfile
import pandas as pd
from alphalab import releases


def part(*rows): return dict(zip(("form", "acceptanceDateTime", "items"), map(list, zip(*rows))))


class Releases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.folder = pathlib.Path(tmp.name)

    def build(self, files):
        with zipfile.ZipFile(self.folder / "s.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for name, content in files.items(): z.writestr(name, json.dumps(content))
        return [(c, str(t)) for c, t in releases.build(self.folder / "s.zip", jobs=1).itertuples(index=False)]

    def test_finds_the_earnings_releases_of_a_company_without_a_ticker(self):
        """New York is 5 hours behind UTC in January and 4 in October. Item 12 was the code until August 2004."""
        got = self.build({
            "CIK0000000009.json": {"tickers": [], "filings": {"files": [], "recent": part(
                ("8-K", "2008-01-10T21:30:59.000Z", "2.02,9.01"), ("8-K", "2021-01-04T14:00:00.000Z", "2.02"),
                ("8-K", "2008-02-01T14:00:00.000Z", "8.01"),
                ("10-Q", "2008-02-02T14:00:00.000Z", "2.02"))}},
            "CIK0000000009-submissions-001.json": part(("8-K", "2003-10-15T20:30:00.000Z", "7,12")),
            "CIK0000000008.json": {"tickers": ["X"], "filings": {"files": [], "recent": part(
                ("8-K", "2019-10-15T11:00:00.000Z", "2.02"))}},
            "placeholder.txt": {}})
        self.assertEqual(got, [(8, "2019-10-15 07:00:00"), (9, "2003-10-15 16:30:00"), (9, "2008-01-10 16:30:00")])

    def test_the_saved_text_reads_back_and_refuses_the_sealed_years(self):
        t = pd.DataFrame({"cik": [8, 9, 9], "time": pd.to_datetime(["2019-10-15 07:00", "2003-10-15 16:30", "2020-12-31 23:59"])})
        path = self.folder / "r.txt"
        releases.save(t, path)
        self.assertEqual(path.read_text(), "8 201910150700\n9 200310151630 202012312359\n")
        pd.testing.assert_frame_equal(releases.load(path), t, check_dtype=False)
        path.write_text("8 202101010000\n")
        with self.assertRaisesRegex(ValueError, "holdout"): releases.load(path)

    def test_the_real_table_has_companies_that_failed(self):
        """SEC company number, and the year of the bankruptcy filing. Bear Stearns and Countrywide were sold in distress to JPMorgan
        and Bank of America instead. The company's own 8-Ks of those years report each event."""
        failed = {806085: 2008,    # Lehman Brothers
                  777001: 2008,    # Bear Stearns
                  25191: 2008,     # Countrywide
                  104599: 2008,    # Circuit City
                  1085734: 2010,   # Blockbuster
                  96289: 2015,     # RadioShack
                  945436: 2016,    # SunEdison
                  1310067: 2018}   # Sears Holdings
        last = releases.load().groupby("cik").time.max().dt.year
        for cik, year in failed.items(): self.assertIn(last[cik], (year - 1, year), cik)
