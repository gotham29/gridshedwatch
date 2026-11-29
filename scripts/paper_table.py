#!/usr/bin/env python3
"""Rebuild the paper's baselines table (protocol v4.0) from the package and the frozen snapshot.

Usage: python scripts/paper_table.py [forecast forecast_early import csd random]
Each baseline gives every hour one score, its percentile among all its earlier values from 2019 on.
An alert starts at the third hour in a row at or above a threshold (baselines.alert_starts) and is
raised when EIA has published that hour's data: the day-ahead forecast by 10 a.m. Eastern on its own
day, demand and net generation by 10 a.m. Eastern the next day (baselines.published). Each threshold is set on 2019 alone, before any
event, so that the median grid raises 12 alerts that year, then frozen for 2020 to 2026. Random alerts
are placed at random hours, 12 a year on each grid, with 20 seeds. Alerts are written in the submission
format to results/v4.0/alerts/<baseline>.csv, so `gridshedwatch score-alerts` gives the same numbers,
and the table to results/v4.0/baselines.csv, with each threshold."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gridshedwatch import data, verify  # noqa: E402
from gridshedwatch.baselines import alerts_frozen, csd, dfanom, imanom, to_p  # noqa: E402
from gridshedwatch.config import CAL_START  # noqa: E402

RATE, RANDOM_SEEDS = 12, 20
DAYS_LATE = {"forecast": 0, "forecast_early": -1, "import": 1, "csd": 1}   # days after its own day the data are out
# forecast_early: the same forecasts a day earlier, as the operators have them (a sensitivity check)
OUT = ROOT / "results" / "v4.0"


BASELINES = {                       # name: one percentile score per hour for a grid
    "forecast": lambda g: dfanom.scores(g, CAL_START).iloc[:, 0].to_numpy(),
    "forecast_early": lambda g: dfanom.scores(g, CAL_START).iloc[:, 0].to_numpy(),
    "import": lambda g: imanom.scores(g, CAL_START).iloc[:, 0].to_numpy(),
    "csd": lambda g: to_p(csd.scores(g, CAL_START).mean(axis=1).to_numpy()),
    "random": None,
}


def random_alerts(grids) -> list:
    """RATE alerts a year on each grid at uniformly random hours (Poisson count), per seed."""
    rows = []
    for k in range(RANDOM_SEEDS):
        for i, g in enumerate(grids):
            tb = data.timebase(g)
            live = tb.loc[tb.in_warmup == 0, "timestamp"].to_numpy()
            rng = np.random.default_rng([2000 + k, i])
            n = rng.poisson(RATE * data.scored_years(g))
            rows += [(k, g, t) for t in np.sort(rng.choice(live, n, replace=False))]
    return rows


def alerts(name: str) -> pd.DataFrame:
    _, _, grids, _, _ = verify.setup()
    if name == "random":
        return pd.DataFrame(random_alerts(grids), columns=["seed", "grid", "start_utc"]), None
    pairs, threshold = alerts_frozen({g: BASELINES[name](g) for g in grids}, RATE, DAYS_LATE[name])
    return pd.DataFrame([(0, g, t) for g, t in pairs], columns=["seed", "grid", "start_utc"]), threshold


def main(names):
    (OUT / "alerts").mkdir(parents=True, exist_ok=True)
    table = OUT / "baselines.csv"
    rows = pd.read_csv(table, index_col=0).to_dict("index") if table.exists() else {}
    for name in names:
        path = OUT / "alerts" / f"{name}.csv"
        threshold = rows.get(name, {}).get("threshold")
        if not path.exists():
            df, threshold = alerts(name)
            df.to_csv(path, index=False)
        s = verify.score(verify.read(path))
        rows[name] = dict(threshold=threshold, **{k: json.dumps(v) if isinstance(v, dict) else v for k, v in s.items()})
        print(name, s, flush=True)
    pd.DataFrame.from_dict(rows, orient="index").to_csv(table)


if __name__ == "__main__":
    main(sys.argv[1:] or list(BASELINES))
