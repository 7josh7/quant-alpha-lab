"""The README's tables must say what the saved results say."""
import json, re
import pytest
from alphalab import data
from alphalab.registry import IDEAS, LATER_IDEAS, NEWS_IDEAS, STUDY4_TRIES
from alphalab.stats import format_sharpe, luck_hurdle

README = (data.ROOT / "README.md").read_text(encoding="utf-8")
RESULTS = data.ROOT / "results"
KIND = {"Bet against a 5-day move without": 0, "Bet against a 5-day move with ": 1, "Follow a big move on an e": 0,
        "Follow a big move on any": 1, "Difference": 2}


def saved(name):
    return json.loads((RESULTS / name).read_text())


def default_results():
    """{H number: {period: summary}} for the default setting of every idea."""
    out = {}
    for r in saved("study1.json")["rows"]:
        if r["default"]: out.setdefault(r["idea"].split("_")[0], {})[r["period"]] = r
    out["H7"] = saved("study3.json")["rows"][0]
    return out | {k.split("_")[0]: v["rows"][0] for k, v in saved("study4.json").items()}


def wrong_numbers(text):
    """Where the README disagrees with the saved results: the result tables, the hurdles and the count of ideas. The H4 table of
    holdings and numbers in running text are not checked."""
    cells = [[c.strip() for c in line.strip("|\n").split("|")] for line in text.splitlines() if line.startswith("|")]
    bad = []
    def expect(where, said, right):
        if said != right: bad.append(f"{where}: README says {said}, results say {right}")

    # Ideas: days, gross, net, and the break-even costs named in the last column.
    seen, idea = set(), None
    for c in cells:
        if len(c) != 6 or c[1] not in ("dev", "val"): continue
        idea = c[0].split()[0] if c[0] else idea
        r = default_results()[idea][c[1]]; seen.add((idea, c[1]))
        expect(f"{idea} {c[1]} days", c[2], str(r["days"]))
        for k, said in (("gross", c[3]), ("net", c[4])):
            expect(f"{idea} {c[1]} {k}", said, format_sharpe(r[f"sharpe_{k}"], r[f"sharpe_{k}_90"]))
        for bp, q in re.findall(r"even at (\S+) bp(?: in (dev|val))?", c[5]):
            if not q: bad.append(f"{idea}: break-even {bp} bp without a period"); continue
            expect(f"{idea} {q} break-even", bp, f"{default_results()[idea][q]['breakeven_bps']:.1f}")
    expect("ideas in the table", seen, {(h, q) for h in default_results() for q in ("dev", "val")})

    # Corrective AI, against the printed scores.
    rules, idea, n = {}, None, 0
    for line in (RESULTS / "study2.txt").read_text().splitlines():
        if m := re.match(r"(H\d)_", line): idea = m[1]
        elif idea and (x := re.findall(r"-?\d+\.\d\d \[.*?\]", line)):
            rules[idea, line.split()[0]] = x[1], re.search(r"% +(\S+ to \S+)", line)[1]
    for c in cells:
        if len(c) != 3 or not (m := re.match(r"(H[34]) (alone|with (?:the )?(AI|best shuffled|dispersion).*)", c[0])): continue
        n += 1
        rule = {None: "primary", "AI": "ai", "dispersion": "dispersion"}.get(m[3]) or re.search(r"`(\w+)`", c[0])[1]
        if rule.startswith("shuffle"):
            expect("best shuffled copy", rule, max((r for h, r in rules if h == m[1] and r.startswith("shuffle")),
                                                   key=lambda r: saved("study2.json")[f"H4_gap_reversal/{r}"]["val"]))
        score, gain = rules[m[1], rule]
        expect(f"{c[0]} score", c[1], score); expect(f"{c[0]} gain", c[2], "n/a" if rule == "primary" else gain)
    expect("corrective AI rows", n, 6)

    # News: profit per move.
    news = saved("study4.json"); n = 0; name = "H8_quiet_reversal"
    for c in cells:
        name = "H9_earnings_drift" if c[0].startswith("Follow a big move on an earnings") else name
        x = [news[name]["similar"][q] for q in ("dev", "val")]
        k = next((k for start, k in KIND.items() if c[0].startswith(start)), None)
        if k is None: continue
        n += 1
        expect(f"{name} {c[0]}", c[1:], [f"{v[0] - v[1]:+.1f} [{v[2]:+.1f}, {v[3]:+.1f}]" if k == 2 else f"{v[k]:+.1f} bp" for v in x])
    expect("news rows", n, 6)

    # Months up, days under water, and val figures, from the printed profile.
    profile = (RESULTS / "profile.txt").read_text(); n = 0
    for c in cells:
        if len(c) == 5 and re.fullmatch(r"H\d", c[0]):
            n += 1
            up, water = re.search(rf"^{c[0]}_\S+ +([\d.]+%) +(\d+)$", profile, re.M).groups()
            long, short, cap, low = re.search(rf"^{c[0]}_\S+ +val +(\S+) +(\S+) +\S+ +(\S+) +(\S+)$", profile, re.M).groups()
            expect(c[0], c[1:], [up, f"{int(water):,}", f"{long} / {short}", "n/a" if cap == "-" else f"{cap} / {low}"])
    expect("profile rows", n, 7)

    one, three = saved("study1.json")["trials"], saved("study3.json")["trials"]
    m = re.search(r"hurdle is ([\d.]+) in Study 1.*?across (\d+) settings.\s+In Study 3 it is ([\d.]+) across (\d+)", text, re.S)
    expect("luck hurdles", m.groups(), (f"{luck_hurdle(one):.2f}", str(len(one)), f"{luck_hurdle(three):.2f}", str(len(three))))
    m = re.search(r"In Study 4 it is ([\d.]+) for H8 and ([\d.]+) for H9, across (\d+) tries", text)
    expect("hurdles of study 4", m.groups(), (*(f"{luck_hurdle(v['trials'], v['tries']):.2f}" for v in news.values()), str(STUDY4_TRIES)))

    every = {**IDEAS, **LATER_IDEAS, **NEWS_IDEAS}
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    m = re.search(r"(\w+) ideas and (\d+) settings were", text)
    expect("count of ideas and settings", (m[1].lower(), int(m[2])), (words[len(every)], sum(1 + len(i.near) for i in every.values())))
    return bad


def test_readme_agrees_with_the_saved_results():
    assert wrong_numbers(README) == []


@pytest.mark.parametrize("right, wrong", [
    ("| 3745 | 0.93 [", "| 3745 | 0.94 ["), ("2.3 bp in dev", "2.4 bp in dev"), ("at 2.3 bp in dev", "at -2.3 bp in dev"),
    ("at 2.3 bp in dev", "at 2.3 bp"), ("(`shuffle2`)", "(`shuffle0`)"), ("hurdle is 1.92", "hurdle is 1.29"), ("+0.25 to +1.18", "+0.26 to +1.18"),
    ("+19.1 bp", "+11.9 bp"), ("+19.7, +106.8", "+19.7, +108.6"), ("1,458", "1,485"), ("Nine ideas and 37", "Nine ideas and 38")])
def test_a_planted_error_is_found(right, wrong):
    assert README.count(right) == 1
    assert len(wrong_numbers(README.replace(right, wrong))) >= 1
