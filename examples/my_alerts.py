#!/usr/bin/env python3
"""Template: score a method that raises its own alerts.

Any method that decides when to raise an alert can be scored: write one row per alert
(grid, start_utc[, seed]) for all 48 grids and run `gridshedwatch score-alerts`. Use only data
published by the alert's time. Here, as a placeholder, an alert starts when demand has run
above its day-ahead forecast by more than its 2019 99th percentile for 3 hours in a row, raised
once EIA has published that demand (10 a.m. Eastern the next day), at most one a week per grid.
Replace `my_alerts` with your method; it may use any data, including weather.

Run:  python examples/my_alerts.py && gridshedwatch score-alerts my_alerts.csv --name "My rule"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gridshedwatch import alerts, data  # noqa: E402
from gridshedwatch.baselines import published  # noqa: E402

Q, HOURS, QUIET_DAYS = 0.99, 3, 7   # 2019 percentile, hours in a row, days between alerts


def my_alerts(grid: str) -> list:
    w = data.clean_eia930(grid)                          # hourly D, DF, NG (UTC)
    excess = (w.D - w.DF) / w.DF
    cal = excess[excess.index.year == 2019]              # learn the threshold from 2019 only
    lo, hi = alerts.scored_period(grid)
    excess = excess[(excess.index >= lo) & (excess.index <= hi)]
    on = excess > cal.quantile(Q)
    run = on.groupby((~on).cumsum()).cumsum()           # hours in a row above the threshold
    rows, last = [], None
    for t in pd.to_datetime(published(run.index[run == HOURS], 1)):   # raised once EIA has the data
        if last is None or t - last >= pd.Timedelta(days=QUIET_DAYS):
            rows.append(dict(grid=grid, start_utc=t.strftime("%Y-%m-%d %H:%M")))
            last = t
    return rows


if __name__ == "__main__":
    df = pd.DataFrame([r for g in data.grids("2.0") for r in my_alerts(g)])
    df.to_csv("my_alerts.csv", index=False)
    print(f"wrote my_alerts.csv ({len(df)} alerts); now: gridshedwatch score-alerts my_alerts.csv --name 'My rule'")
