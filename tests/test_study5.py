"""Study 5's own code: settling stocks that vanish, checking the data first, and scoring as study 4 did."""
import json, pathlib, sys, types
import numpy as np, pandas as pd, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "quantconnect"))
import core
from alphalab import data, filings, looks
from alphalab.registry import STUDY5_CHECKS, STUDY5_SETUP

nan = np.nan


def panel(close, start="2010-01-04", open_=None):
    c = np.array(close, float); T, N = c.shape
    return data.Panel(pd.bdate_range(start, periods=T), [str(i) for i in range(N)], c if open_ is None else np.array(open_, float),
                      c, c, c, np.where(np.isfinite(c), 1., nan), np.zeros(T))


def test_a_stock_that_vanishes_is_closed_and_one_that_pauses_is_kept():
    """Stock 0 falls from 100 to 40 and vanishes: failed. Stock 1 vanishes at 90, bought by another. Stock 2 pauses for a day.
    Stock 3 starts late."""
    p = panel([[100, 100, 10, nan], [40, 90, nan, 5], [nan, nan, 12, 5], [nan, nan, 12, 5]])
    s = core.settle(p, STUDY5_SETUP)
    np.testing.assert_array_equal(s.panel.close, [[100, 100, 10, nan], [40, 90, 10, 5], [nan, nan, 12, 5], [nan, nan, 12, 5]])
    np.testing.assert_array_equal(s.panel.volume[:, 2], [1, nan, 1, 1])
    np.testing.assert_array_equal(s.failed, [True, False, False, False])
    np.testing.assert_allclose(s.long_loss, [[0] * 4, [0] * 4, [.55, 0, 0, 0], [0] * 4])
    np.testing.assert_allclose(s.exits.open[2:, :2], [[18, 90], [18, 90]])       # 45% of 40, and 90


def test_a_fall_counts_as_failure_only_against_the_last_120_days():
    close = np.full((130, 2), 10.); close[0] = 100; close[9, 0] = close[8, 1] = 21; close[129] = nan
    np.testing.assert_array_equal(core.settle(panel(close), STUDY5_SETUP).failed, [True, False])   # the window is days 9 to 128


def made_up(N=30, seed=0):
    """Thirty stocks from 2003 to 2020 with releases every quarter. On those days they move three times as much."""
    g = np.random.default_rng(seed); dates = pd.bdate_range("2003-01-02", "2020-12-31"); T = len(dates)
    r = g.normal(0, .01, (T, N)); day = np.arange(100, T, 63); r[day] *= 3
    p = data.Panel(dates, list(range(N)), *[100 * np.exp(np.cumsum(r, 0))] * 4, g.uniform(1, 2, (T, N)), np.zeros(T))
    t = pd.DataFrame([(j, dates[d] + pd.Timedelta(hours=9)) for j in range(N) for d in day], columns=["cik", "time"])
    return p, t


SMALL = {**STUDY5_SETUP, "ranks": (6, 25), "comparison": (20, 5, 50)}
EASY = {**STUDY5_CHECKS, "known": {}, "known_least": 0, "linked": 0}
BEGIN = pd.Timestamp("2003-01-02")


def always(ciks): return [(j, BEGIN, c) for j, c in enumerate(ciks)]


def study(p, t, setup=SMALL, rules=EASY, ciks=None, before=(0., .5)):
    said = []
    core.study(p, ["T%d" % i for i in range(len(p.names))], always(ciks or p.names), t, setup, rules, before, said.append)
    return "\n".join(said)


def test_good_data_are_scored():
    p, t = made_up(); good = study(p, t)
    assert "Verdict" in good and "net Sharpe" in good and "STOP" not in good


@pytest.mark.parametrize("letter", "ABCDEF")
def test_each_data_check_stops_the_program_on_its_own(letter):
    """One planted fault for each check, which only that check notices. Then nothing about profit is shown."""
    p, t = made_up(); setup, rules, ciks = SMALL, EASY, list(p.names)
    if letter == "A": rules = {**EASY, "known": {"T7": 2008}, "known_least": 1}             # T7 never ends
    if letter == "B": setup = {**SMALL, "ranks": (6, 31)}                                   # only 30 stocks
    if letter == "C": ciks[::3] = [0] * 10                                                  # a third have no company number
    if letter == "D": t = t[t.groupby("cik").cumcount() % 2 == 0]                           # two releases a year, not four
    if letter == "E": t = t.assign(time=t.time + pd.Timedelta(days=7))                      # the wrong days
    if letter == "F": p.close[2000:2010, 7] *= .3; p.close[2010:, 7] = nan; ciks[7] = 0     # failed, and not linked
    if letter == "F": rules = {**EASY, "linked": .6}
    text = study(p, t, setup, rules, ciks)
    assert [line[6] for line in text.splitlines() if line.startswith("  NO ")] == [letter]
    assert "STOP" in text and not any(x in text for x in ("Sharpe", "bp", "Verdict", "net"))


def test_known_failures_need_the_right_name_and_year():
    p, t = made_up(); p.close[1500:, 7] = nan                              # 1,500 business days after 2003-01-02 is 2008-10-02
    find = lambda **known: study(p, t, rules={**EASY, "known": known, "known_least": 1})
    assert "STOP" not in find(T7=2008)
    assert "STOP" in find(T7=2009) and "STOP" in find(T8=2008)


def test_the_sealed_years_are_refused():
    p, t = made_up(); p.dates = p.dates[:-1].append(pd.DatetimeIndex(["2021-01-04"]))
    with pytest.raises(ValueError, match="sealed"): study(p, t)


@pytest.mark.skipif(not (data.CACHE / "stocks_visible.npz").exists() or not filings.TABLE.exists(), reason="needs the price file")
def test_it_reproduces_study_4_on_our_own_prices(monkeypatch):
    """Study 4's saved H9 results are the answer. Same prices, ranks and costs; the releases come from the new table."""
    from alphalab import releases
    monkeypatch.setattr(looks, "add", lambda *a: None)
    p = data.load("stocks")
    cik = {x["ticker"]: x["cik_str"] for x in json.loads((filings.FOLDER / "tickers.json").read_bytes()).values()}
    per = {q: data.mask(p.dates, q) & (p.dates >= "2004-01-01") for q in ("dev", "val")}
    found = core.join(always([cik.get(n, 0) for n in p.names]), releases.load())
    got = core.score(core.settle(p, STUDY5_SETUP), found, core.SETTINGS[:1], 300, 5, 50, per)
    want = json.loads((data.CACHE.parent / "results/study4.json").read_text())["H9_earnings_drift"]
    for q in ("dev", "val"):
        for k in ("sharpe_net", "sharpe_gross", "maxdd", "beta", "breakeven_bps"):
            assert got.rows[0][q][k] == pytest.approx(want["rows"][0][q][k], abs=1e-3), (q, k)
        assert got.similar[q][0] == pytest.approx(want["similar"][q][0], abs=.2)


def test_later_prices_and_releases_change_nothing_earlier(monkeypatch):
    p, t = made_up(); k = 100 + 63 * 46; per = {q: data.mask(p.dates, q) for q in ("dev", "val")}    # day k is an earnings day
    g = np.random.default_rng(1); shock = np.ones(p.close.shape); shock[k:] = np.exp(np.cumsum(g.normal(0, .05, shock[k:].shape), 0))
    other = data.Panel(p.dates, p.names, *[p.close * shock] * 4, np.where(shock == 1, p.volume, g.uniform(1, 9, shock.shape)), p.cash)
    p.close[k + 50:, 3] = nan                                          # it ends in one world only
    fewer = t[t.time < p.dates[k]]
    def run(p, t):
        s, t = core.settle(p, SMALL), core.join(always(p.names), t)
        return core.score(s, t, core.SETTINGS[:1], (6, 25), 15, 100, per).net[:k], core.sg.earnings_drift(s.panel, universe=(6, 25), table=t)[:k]
    for a, b in zip(run(p, t), run(other, fewer)): np.testing.assert_array_equal(a, b)
    honest = core.sg.earnings_drift                                    # planted fault: decide with what is known three days later
    monkeypatch.setattr(core.sg, "earnings_drift", lambda *a, **b: np.roll(honest(*a, **b), -3, 0))
    for a, b in zip(run(p, t), run(other, fewer)): assert not np.array_equal(a, b)


def test_a_company_that_changes_its_number_keeps_its_releases():
    """Stock 0 has number 5 until June 2010 and 6 after. Stock 1's number, 7, is first known in June, and is used for earlier days too."""
    day = lambda x: pd.Timestamp("2010-" + x)
    numbers = [(0, day("01-04"), 5), (1, day("01-04"), 0), (0, day("06-01"), 6), (1, day("06-01"), 7)]
    t = pd.DataFrame([(5, day("02-01")), (5, day("07-01")), (6, day("02-02")), (6, day("07-02")), (7, day("02-03")), (0, day("02-04"))],
                     columns=["cik", "time"])
    got = core.join(numbers, t)
    assert sorted(zip(got.name, got.time)) == [(0, day("02-01")), (0, day("07-02")), (1, day("02-03"))]


def test_stocks_that_are_never_ranked_change_nothing():
    """They are dropped to save memory. Ten tiny stocks join: the results are the same, line by line, after the first line."""
    p, t = made_up(); g = np.random.default_rng(2); T = len(p.dates); tiny = 100 * np.exp(np.cumsum(g.normal(0, .02, (T, 10)), 0))
    wide = data.Panel(p.dates, list(range(40)), *[np.hstack([p.close, tiny])] * 4, np.hstack([p.volume, np.full((T, 10), 1e-6)]), p.cash)
    assert study(wide, t).splitlines()[1:] == study(p, t).splitlines()[1:]


def pasted(monkeypatch):
    """The file to paste, loaded without QuantConnect."""
    class Any:
        def __getattr__(self, name): return None
    import datetime as dt
    monkeypatch.setitem(sys.modules, "AlgorithmImports", types.SimpleNamespace(QCAlgorithm=object, Resolution=Any(), Universe=Any(),
        DataNormalizationMode=Any(), datetime=dt.datetime, timedelta=dt.timedelta, time=dt.time))
    module = types.ModuleType("paste"); monkeypatch.setitem(sys.modules, "paste", module)
    exec(compile((pathlib.Path(core.__file__).parent / "study5_paste.py").read_text(encoding="utf-8"), "paste", "exec"), module.__dict__)
    return module


def test_the_file_to_paste_is_current_and_says_the_same_as_the_lab(monkeypatch):
    import build
    text = (pathlib.Path(build.__file__).parent / "study5_paste.py").read_text(encoding="utf-8")
    assert text == build.build(commit=text.split("quant-alpha-lab/")[1].split("/")[0])
    assert "2021" not in text and "set_end_date(2020, 12, 31)" in text
    module = pasted(monkeypatch)
    p, t = made_up(); said = []
    module.study(p, ["T%d" % i for i in range(30)], always(p.names), t, SMALL, EASY, [0., .5], said.append)
    assert "Verdict" in "\n".join(said) and "\n".join(said) == study(p, t, before=[0., .5])
    assert len("\n".join(said)) + 25 * len(said) < 9000                 # QuantConnect allows 10 KB and adds the time to each line


def test_the_program_refuses_an_earnings_table_that_is_cut_short_or_runs_into_the_sealed_years(monkeypatch):
    module = pasted(monkeypatch); program = object.__new__(module.Study5); module.RELEASED = 2
    def table(text): program.download = lambda address: text; return program.table()
    assert list(table("8 201910150700 202012312359\n").cik) == [8, 8]
    for bad in ("8 201910150700\n", "8 201910150700 202101010900\n"):
        with pytest.raises(ValueError, match="did not arrive whole"): table(bad)


def test_the_program_lists_stocks_monthly_and_never_asks_for_later_or_earlier_prices(monkeypatch):
    """Two places a month. AAA and BBB join on 2 January 2020, CCC on 3 February; DDD has no company data, and EEE is too small."""
    import datetime as dt
    module = pasted(monkeypatch); q = object.__new__(module.Study5); module.SETUP = {**STUDY5_SETUP, "listed": 2}; asked = []
    q.listed, q.tickers, q.numbers, q.known, q.parts, q.month = {}, {}, [], {}, [], None
    q.cik = lambda symbol: 77; q.end_date = dt.datetime(2020, 12, 31, 23, 59)
    def company(name, dollars, cik, day, has=True):
        return types.SimpleNamespace(symbol=Symbol(name), dollar_volume=dollars,
                                     has_fundamental_data=has, end_time=dt.datetime(2020, *day, 16), company_reference=types.SimpleNamespace(cik=cik))
    class Symbol(str):
        value = property(str)
    q.first_of_month([company("AAA", 9, "11", (1, 2)), company("BBB", 8, "", (1, 2)), company("DDD", 99, "13", (1, 2), False), company("EEE", 1, "14", (1, 2))])
    q.first_of_month([company("CCC", 99, "12", (1, 3))])                # not the first day of a month
    q.first_of_month([company("AAA", 9, "21", (2, 3)), company("CCC", 99, "12", (2, 3)), company("BBB", 1, "", (2, 3))])
    assert {str(k): (j, str(day)) for k, (j, day) in q.listed.items()} == {"AAA": (0, "2020-01-02"), "BBB": (1, "2020-01-02"), "CCC": (2, "2020-02-03")}
    assert [(j, str(d), c) for j, d, c in q.numbers] == [(0, "2020-01-02", 11), (1, "2020-01-02", 77), (0, "2020-02-03", 21), (2, "2020-02-03", 12)]
    def history(symbols, start, end, resolution, **how):
        asked.append((start, end)); assert how["fill_forward"] is False
        days = [dt.datetime(2020, *d, 9, 30) for d in ((1, 2), (1, 3), (2, 3), (2, 4))]
        index = pd.MultiIndex.from_product([symbols, days], names=["symbol", "time"])
        return pd.DataFrame(1., index, ["open", "high", "low", "close", "volume"])
    q.history = history; q.collect()
    days, who, x = (np.concatenate(a) for a in zip(*q.parts))
    assert [(int(j), str(d)[5:10]) for j, d in zip(who, days)] == [(0, "01-03"), (0, "02-03"), (0, "02-04"), (1, "01-03"), (1, "02-03"), (1, "02-04"), (2, "02-04")]
    assert x.shape == (7, 3) and all(end <= dt.datetime(2020, 12, 31, 23, 59) for _, end in asked)
