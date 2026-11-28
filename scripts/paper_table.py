#!/usr/bin/env python3
"""Rebuild the paper's baselines table (protocol v4.0) from the package and the frozen snapshot.

Usage: python scripts/paper_table.py [random forecast import csd]
Each baseline runs through the shared watch rule at 12 alerts a year on the median grid. The import
baseline and the early-warning indicator are moved a day later, since EIA publishes net generation
the next morning (the import baseline does this itself, in baselines/imanom.py). The random baseline is
the frozen v3.0 random alerts (results/v3.0/methods/random/alerts.csv, 5 seeds), rescored. Alerts are written
in the submission format to results/v4.0/alerts/<baseline>.csv, so `gridshedwatch score-alerts` gives
the same numbers, and the table to results/v4.0/baselines.csv."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gridshedwatch import benchmark, verify  # noqa: E402
from gridshedwatch.baselines import csd, dfanom, imanom  # noqa: E402

RATE = 12
OUT = ROOT / "results" / "v4.0"


def late(p: pd.DataFrame, hours: int = 24) -> pd.DataFrame:
    return p.shift(hours).fillna(0)


RANDOM_V3 = ROOT / "results" / "v3.0" / "methods" / "random" / "alerts.csv"
BASELINES = {                                   # name: (seeds, scores for one grid and seed)
    "random": None,
    "forecast": ([0], lambda g, k: dfanom.scores(g)),
    "import": ([0], lambda g, k: imanom.scores(g)),
    "csd": ([0], lambda g, k: late(csd.scores(g))),
}


def alerts(name: str) -> pd.DataFrame:
    if name == "random":
        df = pd.read_csv(RANDOM_V3)
        return df[df.level == "watch"][["seed", "grid", "start_utc"]]
    seeds, fn_ = BASELINES[name]
    _, _, grids, _, _ = verify.setup()
    fn = benchmark.from_scores({k: {g: fn_(g, k) for g in grids} for k in seeds})
    op = benchmark.Calibrator(fn, list(seeds), grids, "watch")(RATE)
    st = benchmark.starts_at(fn, list(seeds), grids, "watch", op["threshold"], op["persistence"])
    return pd.DataFrame([(k, g, t) for (k, g), v in st.items() for t in v], columns=["seed", "grid", "start_utc"])


def main(names):
    (OUT / "alerts").mkdir(parents=True, exist_ok=True)
    table = OUT / "baselines.csv"
    rows = pd.read_csv(table, index_col=0).to_dict("index") if table.exists() else {}
    for name in names:
        path = OUT / "alerts" / f"{name}.csv"
        if not path.exists():
            alerts(name).to_csv(path, index=False)
        s = verify.score(verify.read(path))
        rows[name] = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in s.items()}
        print(name, s, flush=True)
    pd.DataFrame.from_dict(rows, orient="index").to_csv(table)


if __name__ == "__main__":
    main(sys.argv[1:] or list(BASELINES))
