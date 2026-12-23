"""The log of who opened real prices and which positions they tried on them.
Run:  python -m alphalab.looks    to count the tries of each script."""
import contextlib, csv, datetime as dt, hashlib, pathlib, subprocess, sys, time
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]

FILE = ROOT / "results" / "looks.csv"
HEAD = ["first_seen", "script", "prices", "positions"]


def rows():
    if not FILE.exists(): return []
    with open(FILE, newline="", encoding="utf-8") as f: return [r for r in csv.reader(f) if len(r) == len(HEAD)][1:]


@contextlib.contextmanager
def alone():
    """Let one process write at a time. The system frees the lock when a process dies."""
    with open(FILE.with_suffix(".lock"), "a") as f:
        if sys.platform == "win32":
            import msvcrt
            stop = time.monotonic() + 60
            while True:
                try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); break
                except OSError:
                    if time.monotonic() > stop: raise
                    time.sleep(.005)
            try: yield
            finally: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
            yield


def script():
    """The running script: its place in the repository, or only its name when it lies outside."""
    path = pathlib.Path(sys.argv[0] or "typed in").resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else f"{path.name} (outside)"


def add(prices, positions=""):
    """One line per script, prices and set of positions. Doing the same again adds nothing."""
    look = [script(), prices, positions]
    if look[0].startswith("tests/") or sys.argv[0].endswith("-m unittest"): return
    with alone():
        if any(r[1:] == look for r in rows()): return
        new = not FILE.exists()
        with open(FILE, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            if new: w.writerow(HEAD)
            elif not FILE.read_bytes().endswith(b"\n"): f.write("\n")      # someone was stopped while writing
            w.writerow([dt.date.today().isoformat()] + look)


def tried(p, weights, fill):
    """Log a backtest on real prices. The code stands for its positions, so new costs are not a new try."""
    if not p.source: return
    w = np.round(np.asarray(weights, float), 6) + 0.
    wait = np.isnan(w).all(1, keepdims=True) & (fill != "open_to_close")      # an empty row means: change nothing
    w = np.where(wait, np.inf, np.nan_to_num(w))
    add(p.source, hashlib.sha1(fill.encode() + w.tobytes()).hexdigest()[:12])


def tries(keep=lambda script: True):
    """The different sets of positions tried by the scripts we `keep`."""
    return {tuple(r[2:]) for r in rows() if r[3] and keep(r[1])}


def report():
    ours = set(subprocess.run(
        ["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split())
    log = rows()
    out = [f"{'script':28}{'tries':>6}  first seen"]
    for name in sorted({r[1] for r in log}):
        n, note = len(tries(lambda s: s == name)), ""
        if name not in ours: note = "  not in the repository" + (
            "" if n else ", opened prices without our backtester: ask what it tried")
        out.append(f"{name:28}{n:6}  {min(r[0] for r in log if r[1] == name)}{note}")
    everything, kept = tries(), tries(lambda s: s in ours)
    return "\n".join(out + [f"{len(everything)} different sets of positions in all, {len(everything - kept)} of them only in "
                            "scripts that are not in the repository."])


if __name__ == "__main__":
    print(report())
