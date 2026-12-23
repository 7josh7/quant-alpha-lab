import pytest
from alphalab import looks


@pytest.fixture(autouse=True)
def no_real_log(tmp_path, monkeypatch):
    """Tests may load real prices, but they never write to the real log."""
    monkeypatch.setattr(looks, "FILE", tmp_path / "looks.csv")
