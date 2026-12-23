"""Profile the default settings on the same scored days as Study 1."""
from alphalab import data, profile, stats
from alphalab.registry import IDEAS, LATER_IDEAS
from study1 import simulate, start


def period_row(name, period, r, mask, daily):
    long, short = profile.annual_sides(r, mask)
    gross = r.gross[mask].mean() * stats.DAYS
    capital = f"{'-':>11}{'-':>11}"
    if daily is not None:
        median, bad = profile.capacity_percentiles(daily[mask]) / 1e6
        capital = f"{median:11.2f}{bad:11.2f}"
    return f"{name:19}{period:6}{long:10.2%}{short:10.2%}{gross:10.2%}{capital}"


def report():
    panels = {kind: data.load(kind) for kind in ("etfs", "stocks")}
    periods = [
        "Study 1 and 3 defaults after warm-up. Gross returns are daily means x 252, rounded separately.",
        "H1 and H7 charge cash to longs and credit shorts on positions held during the day.",
        "Capital ($M) on order days when the first stock reaches 1% of its prior 20-day mean",
        "dollar volume. Orders use drifted weights. H4 counts entries only.",
        "",
        f"{'Idea':19}{'Period':6}{'Long':>10}{'Short':>10}{'Gross':>10}{'Median $M':>11}{'P5 $M':>11}",
    ]
    history = ["Net over dev and val together, including unfinished drawdowns.",
               f"{'Idea':19}{'Months up':>10}{'Longest under water (days)':>30}"]
    years = {}
    for name, idea in {**IDEAS, **LATER_IDEAS}.items():
        p = panels[idea.kind]
        r = simulate(p, idea, idea.params)
        scored = start(p)
        daily = profile.daily_capacity(p, r.orders) if idea.kind == "stocks" else None
        for period in ("dev", "val"):
            mask = scored & data.mask(p.dates, period)
            periods.append(period_row(name, period, r, mask, daily))
        dates, net = r.dates[scored], r.net[scored]
        history.append(f"{name:19}{profile.winning_months(dates, net):10.1%}{profile.underwater_days(net):30}")
        years[name.split("_")[0]] = profile.yearly_sharpe(dates, net)

    annual = ["Net Sharpe by calendar year (first scored year may be partial).",
              f"Year  Idea  Days{'Net Sharpe [90%]':>23}"]
    for year in sorted(set().union(*years.values())):
        for key, scores in years.items():
            if year in scores:
                days, s, interval = scores[year]
                annual.append(f"{year}  {key:4}{days:6}{stats.format_sharpe(s, interval):>23}")
    return "\n".join(periods + [""] + history + [""] + annual) + "\n"


if __name__ == "__main__":
    (data.ROOT / "results/profile.txt").write_text(report(), encoding="utf-8")
