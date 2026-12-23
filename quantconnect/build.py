"""Put study 5 into the one file that QuantConnect runs.
Run:  python quantconnect/build.py    Writes quantconnect/study5_paste.py. The parts of the lab it needs are copied without their docstrings."""
import ast, inspect, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path[:0] = [str(ROOT), str(HERE)]
import core, study3, study4
from alphalab import backtest, data, filings, registry, releases, signals, stats

LIMIT = 32_000                                 # QuantConnect's limit for one file on the free plan
ADDRESS = "https://raw.githubusercontent.com/7josh7/quant-alpha-lab/{}/data/releases.txt"
PARTS = [(data, ["Panel"]),
         (backtest, ["Result", "_sides", "legs", "close_returns", "run"]),
         (filings, ["Events", "events"]),
         (signals, ["_roll", "_lag", "liquid", "surprise", "average_liquid", "_follow", "_events", "earnings_drift"]),
         (stats, ["sharpe", "sharpe_with_interval", "format_sharpe", "max_drawdown", "tstat", "prob_sharpe", "luck_hurdle", "deflated_sharpe",
                  "gate", "summary"]),
         (study3, ["against"]), (study4, ["matched", "own_marks", "table", "compared", "verdict"]),
         (core, ["Settled", "settle", "only", "join", "check", "Scored", "score", "study"])]
SHARED = '''
class _Here:
    """In the lab these names are modules. Here everything is in one file."""
    def __getattr__(self, name): return globals()[name]
    def tried(self, *a): pass                  # the log of tries cannot see this run; they are counted by hand
    def mask(self, dates, period): return (dates >= PERIODS[period][0]) & (dates <= PERIODS[period][1])
data = filings = stats = sg = looks = _Here()

def _once(f):
    """Remember the answers for the latest panel, since the same ranks are asked for many times."""
    latest, kept = [None], {}
    def g(p, *a):
        if p is not latest[0]: latest[0] = p; kept.clear()
        if a not in kept: kept[a] = f(p, *a)
        return kept[a]
    return g
liquid, surprise, average_liquid = _once(liquid), _once(surprise), _once(average_liquid)
'''


def plain(source):
    """The code without its docstrings, which only cost space there. The rest stays as written: code printed by a newer Python can be
    wrong in QuantConnect's older one."""
    lines = source.splitlines()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node) is not None:
            text = node.body[0]; assert text.lineno > node.lineno
            lines[text.lineno - 1:text.end_lineno] = [None] * (text.end_lineno - text.lineno + 1)
    return "\n".join(x for x in lines if x is not None)


def before():
    """The dev Sharpes that set the luck hurdle, as in study 4."""
    first, third = (json.loads((ROOT / f"results/study{n}.json").read_text()) for n in (1, 3))
    return first["trials"] + [r["dev"]["sharpe_net"] for r in third["rows"]]


def build(setup=registry.STUDY5_SETUP, rules=registry.STUDY5_CHECKS, commit=None):
    commit = commit or subprocess.check_output(["git", "log", "-1", "--format=%H", "--", "data/releases.txt"], cwd=ROOT, text=True).strip()
    head = [f"Study 5 of quant-alpha-lab. Releases from commit {commit[:7]}."]
    names = [n for _, part in PARTS for n in part]; assert len(names) == len(set(names))
    constants = {"SETUP": setup, "CHECKS": rules, "BEFORE": [round(x, 6) for x in before()], "SETTINGS": core.SETTINGS,
                 "STUDY5_TRIES": registry.STUDY5_TRIES, "DAYS": stats.DAYS, "RELEASES": ADDRESS.format(commit), "RELEASED": len(releases.load()), "HEAD": head,
                 "PERIODS": {q: data.PERIODS[q] for q in ("dev", "val")}}
    text = "\n".join(['"""Study 5 of quant-alpha-lab: made by quantconnect/build.py, do not edit. Rules: STUDY5 in alphalab/registry.py."""',
                      "from __future__ import annotations", "from AlgorithmImports import *", "import dataclasses, warnings",
                      "from typing import NamedTuple", "import numpy as np, pandas as pd", "from scipy import stats as st",
                      "from scipy.special import nctdtrinc", 'warnings.filterwarnings("ignore")',
                      *(f"{k} = {v!r}" for k, v in constants.items()),
                      *(plain(inspect.getsource(getattr(m, n))) for m, part in PARTS for n in part), SHARED,
                      plain((HERE / "algorithm.py").read_text(encoding="utf-8").split("import numpy as np, pandas as pd\n", 1)[1])]) + "\n"
    if len(text.encode()) > LIMIT: raise ValueError(f"{len(text.encode())} bytes, more than QuantConnect allows")
    return text


if __name__ == "__main__":
    (HERE / "study5_paste.py").write_text(build(), encoding="utf-8", newline="\n")
    print(f"{(HERE / 'study5_paste.py').stat().st_size} of {LIMIT} bytes")
