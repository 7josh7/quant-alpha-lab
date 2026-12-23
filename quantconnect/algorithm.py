"""The part that runs only on QuantConnect: list its stocks month by month, collect their prices once at the end, and call `study`."""
from AlgorithmImports import *
import numpy as np, pandas as pd

FIELDS = ["open", "close", "volume"]


class Study5(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2003, 1, 2); self.set_end_date(2020, 12, 31)       # later years are sealed
        self.set_cash(100000); self.settings.daily_precise_end_time = True
        self.universe_settings.resolution = Resolution.DAILY
        self.listed, self.tickers, self.numbers, self.known, self.parts = {}, {}, [], {}, []
        self.month = None
        self.releases = self.table()                       # first, so a blocked download shows at once
        self.add_universe(self.first_of_month)

    def table(self):
        rows = [line.split() for line in self.download(RELEASES).splitlines()]
        t = pd.DataFrame([(int(r[0]), x) for r in rows for x in r[1:]], columns=["cik", "time"])
        t["time"] = pd.to_datetime(t.time, format="%Y%m%d%H%M")
        if len(t) != RELEASED or t.time.max() > pd.Timestamp(PERIODS["val"][1] + " 23:59"):
            raise ValueError(f"the earnings table did not arrive whole: {len(t)} of {RELEASED} rows")
        return t

    def first_of_month(self, companies):
        """Called after each trading day with that day's data. Acts on the first trading day of a month."""
        first = next(iter(companies), None)
        if first is None: return Universe.UNCHANGED
        day = first.end_time.date() if first.end_time.hour else (first.end_time - timedelta(days=1)).date()
        if (day.year, day.month) == self.month: return Universe.UNCHANGED
        self.month = day.year, day.month
        for c in sorted((c for c in companies if c.has_fundamental_data), key=lambda c: -c.dollar_volume)[:SETUP["listed"]]:
            if c.symbol not in self.listed: self.listed[c.symbol] = len(self.listed), day
        for c in companies:
            if c.symbol not in self.listed: continue
            self.tickers[c.symbol] = c.symbol.value; number = self.number(c)
            if c.symbol not in self.known or number not in (0, self.known[c.symbol]):
                self.known[c.symbol] = number; self.numbers.append((self.listed[c.symbol][0], day, number))
        return Universe.UNCHANGED

    def number(self, company):
        text = company.company_reference.cik
        if text and str(text).isdigit(): return int(text)
        return 0 if self.known.get(company.symbol) else self.cik(company.symbol) or 0

    def collect(self):
        """Every listed stock's prices, from the trading day after it joined the list. Once each, since every request opens its file."""
        symbols = list(self.listed)
        for i in range(0, len(symbols), 250):
            some = symbols[i:i + 250]
            h = self.history(some, datetime.combine(min(self.listed[s][1] for s in some), time(23)), datetime.combine(self.end_date.date(), time(23)),
                             Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.ADJUSTED)
            if h.empty: continue
            (names, times), (a, b) = h.index.levels, h.index.codes
            who, joined = (np.array(x)[a] for x in zip(*((self.listed[s][0], np.datetime64(self.listed[s][1])) for s in names)))
            days = times.normalize().to_numpy()[b]; keep = days > joined
            self.parts.append((days[keep], who[keep], h[FIELDS].to_numpy(np.float64)[keep]))

    def on_end_of_algorithm(self):
        self.collect()
        days, who, x = (np.concatenate(a) for a in zip(*self.parts)); self.parts = []
        dates, row = np.unique(days, return_inverse=True)
        op, close, volume = (np.full((len(dates), len(self.listed)), np.nan) for _ in FIELDS)
        for k, field in enumerate((op, close, volume)): field[row, who] = x[:, k]
        op[~(op > 0)] = np.nan; close[~(close > 0)] = np.nan; op = np.where(np.isnan(op), close, op)
        del days, who, x, row
        p = Panel(pd.DatetimeIndex(dates), None, op, close, close, close, volume, np.zeros(len(dates)))
        for line in HEAD: self.log(line)
        study(p, [self.tickers[s] for s in self.listed], self.numbers, self.releases, SETUP, CHECKS, BEFORE, self.log)
