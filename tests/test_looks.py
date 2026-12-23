import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, pytest
from alphalab import backtest as bt, data, looks


@pytest.fixture
def prices(tmp_path, monkeypatch):
    """Made-up prices saved where the real ones would be."""
    monkeypatch.setattr(data, "CACHE", tmp_path)
    monkeypatch.setattr(sys, "argv", [str(tmp_path / "secret" / "try_it.py")])
    np.savez(tmp_path / "etfs_visible.npz", dates=pd.bdate_range("2015-01-05", periods=3).values, names=["A", "B"],
             cash=np.zeros(3), close=[[10., 10.], [11., 10.], [11., 12.]])


def logged():
    return pd.read_csv(looks.FILE, keep_default_na=False)[["script", "prices", "positions"]].values.tolist()


def test_opening_prices_is_logged_once_without_the_folder(prices):
    data.load("etfs"); data.load("etfs")
    assert logged() == [["try_it.py (outside)", "etfs", ""]]
    assert "secret" not in looks.FILE.read_text()


def test_each_new_set_of_positions_on_real_prices_is_one_try(prices):
    p, long_a = data.load("etfs"), np.tile([1., 0.], (3, 1))
    for w, cost in [(long_a, 5), (long_a, 0), (-long_a, 5)]:
        bt.run(p, w, cost)
    bt.run(p.head(2), long_a[:2], 5)
    bt.run_open_to_close(p, long_a, 5)
    # Costs do not make a new try. Shorts, fewer days and another way of trading do.
    tries = [r for r in logged() if r[2]]
    assert len(tries) == 4 and {tuple(r[:2]) for r in tries} == {("try_it.py (outside)", "etfs")}


def test_made_up_prices_are_not_logged():
    x = np.ones((3, 2))
    p = data.Panel(pd.bdate_range("2015-01-05", periods=3), ["A", "B"], x, x, x, x, x, np.zeros(3))
    bt.run(p, x, 5)
    assert not looks.FILE.exists()


def test_report_counts_tries_and_points_out_scripts_we_do_not_keep(prices, monkeypatch):
    p = data.load("etfs")
    for long in (1., .5): bt.run(p, np.tile([long, 0.], (3, 1)), 5)
    monkeypatch.setattr(sys, "argv", [str(looks.ROOT / "STUDY1.py" if sys.platform == "win32" else looks.ROOT / "study1.py")])
    bt.run(p, np.tile([1., 0.], (3, 1)), 5)
    text = looks.report().splitlines()
    assert [line.split()[:2] for line in text[1:3]] == [["study1.py", "1"], ["try_it.py", "(outside)"]]
    assert text[2].split()[2] == "2" and "not in the repository" in text[2] and "not in the repository" not in text[1]
    assert text[-1] == "2 different sets of positions in all, 1 of them only in scripts that are not in the repository."


def test_no_try_is_lost_when_many_write_at_once():
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda i: looks.add("stocks", f"p{i}"), range(300)))
    assert sorted(r[2] for r in logged()) == sorted(f"p{i}" for i in range(300))


def test_report_says_when_a_loose_script_opened_prices_without_the_backtester(prices):
    data.load("etfs")
    assert "opened prices without our backtester: ask what it tried" in looks.report()


def test_opening_the_holdout_is_logged_too(prices, tmp_path, monkeypatch):
    monkeypatch.setattr(data, "ROOT", tmp_path); (tmp_path / "results").mkdir()
    np.savez(tmp_path / "etfs.npz", dates=pd.bdate_range("2021-01-04", periods=1).values, names=["A"], cash=[0.], close=[[10.]])
    data.open_holdout("etfs", "made up")
    assert logged() == [["try_it.py (outside)", "etfs with holdout", ""]]


def test_the_same_positions_written_differently_are_one_try(prices):
    p, nan = data.load("etfs"), np.nan
    w = np.array([[.9, 0.], [nan, nan], [0., -.3]])
    other_nan = np.copysign(nan, -1.)
    for same in (w, w.astype("float32"), np.array([[.9, nan], [other_nan] * 2, [-0., -.3]])): bt.run(p, same, 5)
    assert len([r for r in logged() if r[2]]) == 1
    bt.run(p, np.nan_to_num(w), 5)                 # selling everything on day 2 is not the same as waiting
    assert len([r for r in logged() if r[2]]) == 2


def test_a_backtest_that_was_refused_is_not_a_try(prices):
    p = data.load("etfs")
    with pytest.raises(Exception): bt.run(p, np.ones((3, 2)), 5, fill="yesterday")
    assert not [r for r in logged() if r[2]]


def test_a_half_written_line_does_not_spoil_the_next(prices):
    data.load("etfs")
    with open(looks.FILE, "a") as f: f.write("2026-12-23,try_it")
    looks.add("etfs", "abc")
    assert [r[1:] for r in looks.rows()][-1] == ["try_it.py (outside)", "etfs", "abc"]
    looks.report()


@pytest.mark.parametrize("runner", ["python.exe -m unittest", str(looks.ROOT / "tests" / "test_lab.py")])
def test_the_old_test_runner_adds_nothing(prices, monkeypatch, runner):
    monkeypatch.setattr(sys, "argv", [runner])
    data.load("etfs")
    assert not looks.FILE.exists()
