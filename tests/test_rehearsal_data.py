import pathlib, tempfile, unittest
import numpy as np, pandas as pd
from alphalab import data
from quantconnect.rehearsal_data import write


class RehearsalData(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lean = pathlib.Path(tmp.name) / "Data"
        self.out = pathlib.Path(tmp.name) / "out"
        self.usa = self.out / "equity/usa"
        for folder in ("market-hours", "symbol-properties"):
            (self.lean / folder).mkdir(parents=True)
            (self.lean / folder / "keep.csv").write_text(folder)
        (self.lean / "symbol-properties/security-database.csv").write_text("old")
        self.p = data.Panel(pd.date_range("2000-01-03", periods=3), ["BF-B", "AAPL"],
                            np.array([[1.12506, np.nan], [np.nan, 9], [3, 12]]),
                            np.array([[1.5, np.nan], [3, np.nan], [4, 13]]),
                            np.array([[1, np.nan], [1, 8], [np.nan, 10]]),
                            np.array([[1.25, np.nan], [2, 10], [3, 11.5]]),
                            np.array([[20, np.nan], [6, 100], [7, 3]]), np.zeros(3))

    def test_copies_settings_and_replaces_company_numbers(self):
        write(self.p, {"AAPL": 42, "BF-B": 7}, self.lean, self.out)
        for folder in ("market-hours", "symbol-properties"):
            self.assertEqual((self.out / folder / "keep.csv").read_text(), folder)
        db = "symbol-properties/security-database.csv"
        self.assertEqual((self.lean / db).read_text(), "old")
        # Published AAPL SID for 1998-01-02. Both stocks share that first map date.
        self.assertEqual((self.out / db).read_text().splitlines(), ["BF.B R735QTJ8XC9X,,,,,7", "AAPL R735QTJ8XC9X,,,,,42"])

    def test_map_and_factors_cover_even_a_stock_without_a_company_number(self):
        write(self.p, {"AAPL": 42}, self.lean, self.out)
        db = self.out / "symbol-properties/security-database.csv"
        self.assertEqual(db.read_text().splitlines(), ["AAPL R735QTJ8XC9X,,,,,42"])
        for ticker in ("bf.b", "aapl"):
            mapping = self.usa / "map_files" / f"{ticker}.csv"
            factors = self.usa / "factor_files" / f"{ticker}.csv"
            self.assertEqual(mapping.read_text().splitlines(), [f"19980102,{ticker},N", f"20501231,{ticker},N"])
            self.assertEqual(factors.read_text().splitlines(), ["19980102,1,1,1", "20501231,1,1,0"])

    def test_daily_bars_round_prices_fill_missing_fields_and_skip_absent_days(self):
        from zipfile import ZipFile
        write(self.p, {}, self.lean, self.out)
        # 1.12506 x 10000 = 11250.6. Missing open, low and high take closes of 2, 3 and 10.
        with ZipFile(self.usa / "daily/bf.b.zip") as z:
            self.assertEqual(z.namelist(), ["bf.b.csv"])
            self.assertEqual(z.read("bf.b.csv").decode().splitlines(), [
                "20000103 00:00,11251,15000,10000,12500,20",
                "20000104 00:00,20000,30000,10000,20000,6",
                "20000105 00:00,30000,40000,30000,30000,7"])
        with ZipFile(self.usa / "daily/aapl.zip") as z:
            self.assertEqual(z.read("aapl.csv").decode().splitlines(), [
                "20000104 00:00,90000,100000,80000,100000,100",
                "20000105 00:00,120000,130000,100000,115000,3"])

    def test_names_the_stock_if_any_price_rounds_to_zero(self):
        # 0.00004 x 10000 = 0.4, even with a perfectly usable close.
        self.p.low[0, 0] = .00004
        with self.assertRaisesRegex(ValueError, "BF-B"):
            write(self.p, {}, self.lean, self.out)
        self.assertFalse(self.out.exists())

    def test_refuses_an_existing_folder_before_processing_prices(self):
        self.out.mkdir()
        self.p.close[1, 1] = .00004
        with self.assertRaises(FileExistsError):
            write(self.p, {}, self.lean, self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_coarse_lists_only_present_stocks_in_dollars(self):
        write(self.p, {}, self.lean, self.out)
        coarse = self.usa / "fundamental/coarse"
        # 1.25 x 20 = 25, 2 x 6 = 12, 10 x 100 = 1000, 3 x 7 = 21, 11.5 x 3 = 34.5.
        self.assertEqual((coarse / "20000103.csv").read_text().splitlines(), [
            "BF.B R735QTJ8XC9X,BF.B,1.25,20,25.0,True,1,1"])
        self.assertEqual((coarse / "20000104.csv").read_text().splitlines(), [
            "BF.B R735QTJ8XC9X,BF.B,2.0,6,12.0,True,1,1",
            "AAPL R735QTJ8XC9X,AAPL,10.0,100,1000.0,True,1,1"])
        self.assertEqual((coarse / "20000105.csv").read_text().splitlines(), [
            "BF.B R735QTJ8XC9X,BF.B,3.0,7,21.0,True,1,1",
            "AAPL R735QTJ8XC9X,AAPL,11.5,3,34.5,True,1,1"])

    def test_tiny_coarse_prices_use_decimals_lean_can_read(self):
        # 0.00006 x 10000 rounds up to 1 in the daily file. Coarse keeps the panel price.
        self.p.close[0, 0] = .00006
        self.p.volume[0, 0] = 1
        write(self.p, {}, self.lean, self.out)
        fields = (self.usa / "fundamental/coarse/20000103.csv").read_text().split(",")
        self.assertEqual(fields[2:5], ["0.00006", "1", "0.00006"])

    def test_command_reads_visible_stocks_and_saved_sec_numbers(self):
        from unittest.mock import patch
        from alphalab import filings, looks
        from quantconnect import rehearsal_data
        p, folder = self.p, self.lean.parent
        np.savez(folder / "stocks_visible.npz", dates=p.dates.values, names=p.names, cash=p.cash,
                 open=p.open, high=p.high, low=p.low, close=p.close, volume=p.volume)
        (folder / "tickers.json").write_text('{"0":{"ticker":"BF-B","cik_str":7},"1":{"ticker":"OTHER","cik_str":8}}')
        with (patch.object(data, "CACHE", folder), patch.object(filings, "FOLDER", folder),
              patch.object(looks, "FILE", folder / "looks.csv"), patch("sys.argv", ["rehearsal_data.py", str(self.lean), str(self.out)])):
            rehearsal_data.main()
        db = self.out / "symbol-properties/security-database.csv"
        self.assertEqual(db.read_text().splitlines(), ["BF.B R735QTJ8XC9X,,,,,7"])

    def test_missing_volume_cannot_be_written_as_a_negative_share_count(self):
        self.p.volume[1, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "AAPL"):
            write(self.p, {}, self.lean, self.out)
        self.assertFalse(self.out.exists())
