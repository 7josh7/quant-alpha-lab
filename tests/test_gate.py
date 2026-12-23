from alphalab import stats


def test_gate_needs_all_four():
    marks = lambda *a: list(stats.gate(*a, trials=[.1, .2]).values())
    assert marks(.5, .3, [1, 1, 1, -1], .95) == [True] * 4
    assert marks(.49, .29, [1, 1, -1, -1], .94) == [False] * 4
