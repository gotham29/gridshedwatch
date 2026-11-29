#!/usr/bin/env python3
"""Build gridshedwatch/forecast_ladder.csv: the forecast baseline (baselines/dfanom.py, through the
paper's 3-hour alert rule, thresholds set on 2019) at a ladder of alert rates, each scored by protocol v4.0
(gridshedwatch/verify.py). `gridshedwatch score-alerts` reads it to show the baseline at a
submission's own false-alarm rate."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gridshedwatch import verify  # noqa: E402
from gridshedwatch.baselines import alerts_frozen, dfanom  # noqa: E402
from gridshedwatch.config import CAL_START  # noqa: E402

RATES = (2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 48)


def main(rates=RATES):
    _, _, grids, _, _ = verify.setup()
    p = {g: dfanom.scores(g, CAL_START).iloc[:, 0].to_numpy() for g in grids}
    out = verify.FORECAST_LADDER
    rows = pd.read_csv(out).to_dict("records") if out.exists() and rates != RATES else []
    for r in rates:
        pairs, threshold = alerts_frozen(p, r, 0)
        s = verify.score({0: pairs}, chance=False)
        rows = [x for x in rows if x["rate"] != r] + [dict(rate=r, threshold=threshold, **{k: v for k, v in s.items() if not isinstance(v, dict)})]
        print(rows[-1], flush=True)
    pd.DataFrame(rows).sort_values("rate").to_csv(out, index=False)


if __name__ == "__main__":
    main(tuple(int(x) for x in sys.argv[1:]) or RATES)
