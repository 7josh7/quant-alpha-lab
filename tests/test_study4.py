import study4


def row(net, gross=0., beta=0.):
    return {"sharpe_net": net, "sharpe_gross": gross, "beta": beta}


def test_quiet_moves_must_beat_all_moves_and_moves_with_news_in_both_periods():
    base = {"dev": row(.6, .9), "val": row(.4, .7)}
    worse = {"all": {"dev": row(.5), "val": row(.3)}, "news": {"dev": row(0, .8), "val": row(0, .6)}}
    assert list(study4.own_marks("H8_quiet_reversal", base, worse).values()) == [True, True, True]
    for kind, period, better in (("all", "val", row(.41)), ("news", "dev", row(0, .91))):
        rival = {**worse, kind: {**worse[kind], period: better}}
        assert sum(study4.own_marks("H8_quiet_reversal", base, rival).values()) == 2


def test_a_market_bet_or_a_drift_after_any_big_move_does_not_pass():
    base = {"dev": row(.6, .9), "val": row(.4, .7, beta=-.21)}
    rival = {"other": {"dev": row(0, .8), "val": row(0, .7)}}
    assert list(study4.own_marks("H9_earnings_drift", base, rival).values()) == [False, False]
