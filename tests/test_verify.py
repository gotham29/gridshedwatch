"""Protocol v4.0 (gridshedwatch/verify.py): alert merging and the forecast baseline's reference scores."""
import pandas as pd

from gridshedwatch import verify


def test_merge_within_24h():
    t = pd.Timestamp("2021-02-10 00:00")
    h = pd.Timedelta(hours=1)
    assert verify.merge([t, t + 5 * h, t + 30 * h, t + 40 * h, t + 60 * h]) == [t, t + 30 * h, t + 60 * h]


def test_forecast_baseline_reference():
    """The paper's forecast baseline (scripts/paper_table.py) scores as in its baselines table."""
    s = verify.score(verify.read("results/v4.0/alerts/forecast.csv"), chance=False)
    assert (s["caught"], s["caught_before_notice"], s["with_notice"], s["skill"]) == (8, 0, 4, 0.73)
    assert (s["storm_hit_n"], s["storm_quiet_all_n"], s["caught_day_ahead"]) == (32, 75, 1)
