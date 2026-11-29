#!/usr/bin/env python3
"""Rebuild the paper's baselines table (protocol v4.0) from the package and the frozen snapshot.

Usage: python scripts/paper_table.py [random forecast import csd]
Each baseline gives every hour one score in [0, 1]. An alert starts at the third hour in a row with
the score at or above a threshold, and the next alert needs the score to drop below it first. The
threshold is set, without event labels, so that the median grid raises 12 alerts a year. The import
baseline and the early-warning indicator are moved a day later, since EIA publishes net generation
the next morning (the import baseline does this itself, in baselines/imanom.py). Alerts are written in
the submission format to results/v4.0/alerts/<baseline>.csv, so `gridshedwatch score-alerts` gives
the same numbers, and the table to results/v4.0/baselines.csv."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gridshedwatch import verify  # noqa: E402
from gridshedwatch.baselines import alerts_at_rate, csd, dfanom, imanom, random_scores  # noqa: E402

RATE = 12
OUT = ROOT / "results" / "v4.0"


def late(p, hours: int = 24):
    return pd.Series(p).shift(hours).fillna(0).to_numpy()


BASELINES = {                       # name: (seeds, one score per hour for a grid and seed)
    "random": (range(5), lambda g, k: random_scores.scores(g, k).iloc[:, 0].to_numpy()),
    "forecast": ([0], lambda g, k: dfanom.scores(g).iloc[:, 0].to_numpy()),
    "import": ([0], lambda g, k: imanom.scores(g).iloc[:, 0].to_numpy()),
    "csd": ([0], lambda g, k: late(csd.scores(g).mean(axis=1).to_numpy())),
}


def alerts(name: str) -> pd.DataFrame:
    seeds, score = BASELINES[name]
    _, _, grids, _, _ = verify.setup()
    return pd.DataFrame([(k, g, t) for k in seeds for g, t in alerts_at_rate({g: score(g, k) for g in grids}, RATE)],
                        columns=["seed", "grid", "start_utc"])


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
