"""The log of who opened real prices and which positions they tried on them.
Run:  python -m alphalab.looks    to count the tries of each script."""
import contextlib, csv, datetime as dt, hashlib, pathlib, subprocess, sys, time
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]

FILE = ROOT / "results" / "looks.csv"
HEAD = ["first_seen", "script", "prices", "positions"]


def rows():
    if not FILE.exists(): return []
    with open(FILE, newline="", encoding="utf-8") as f: return list(csv.reader(f))[1:]


@contextlib.contextmanager
def alone():
    """Let one process write at a time. The system frees the lock when a process dies."""
    with open(FILE.with_suffix(".lock"), "a") as f:
        if sys.platform == "win32":
            import msvcrt
            while True:
                try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); break
                except OSError: time.sleep(.005)
            try: yield
            finally: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
            yield


def add(prices, positions=""):
    """One line per script, prices and set of positions. Doing the same again adds nothing."""
    look = [pathlib.PureWindowsPath(sys.argv[0]).name or "interactive", prices, positions]
    with alone():
        if any(r[1:] == look for r in rows()): return
        new = not FILE.exists()
        with open(FILE, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            if new: w.writerow(HEAD)
            w.writerow([dt.date.today().isoformat()] + look)


def tried(p, weights, fill):
    """Log a backtest on real prices. The code stands for its positions, so new costs are not a new try."""
    if p.source: add(p.source, hashlib.sha1(fill.encode() + (np.round(weights, 8) + 0.).tobytes()).hexdigest()[:12])


def report():
    ours = {pathlib.PurePath(f).name for f in subprocess.run(
        ["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()}
    log = rows(); tries = lambda keep: {tuple(r[2:]) for r in log if r[3] and keep(r[1])}
    out = [f"{'script':28}{'tries':>6}  first seen"]
    for name in sorted({r[1] for r in log}):
        out.append(f"{name:28}{len(tries(lambda s: s == name)):6}  {min(r[0] for r in log if r[1] == name)}"
                   + ("" if name in ours else "  not in the repository")
                   + ("" if name in ours or tries(lambda s: s == name) else ", opened prices without our backtester: ask what it tried"))
    everything, kept = tries(lambda s: True), tries(lambda s: s in ours)
    return "\n".join(out + [f"{len(everything)} different sets of positions in all, {len(everything - kept)} of them only in "
                            "scripts that are not in the repository."])


if __name__ == "__main__":
    print(report())
