"""Supply control: how much the grid leans on imports for the time of year: demand minus net generation,
minus the median of the same hour in the previous four weeks (the rule the seasonal signals use), as a
causal percentile, for every signal. Deterministic. An alert from it can only be raised once EIA has
published the day's net generation, the next morning (baselines.published)."""
import pandas as pd

from .. import data
from ..config import SEASONAL_LAGS, SIGNALS
from . import to_p

def scores(grid: str, start=data.RUN_START) -> pd.DataFrame:
    w = data.clean_eia930(grid)
    x = (w["D"] - w["NG"]).asfreq("h").reindex(data.timebase(grid, start)["timestamp"]).ffill()
    base = pd.concat([x.shift(L) for L in SEASONAL_LAGS], axis=1).median(axis=1)
    p = to_p((x - base).fillna(0).to_numpy(float))
    return pd.DataFrame({f"p_{f}": p for f in SIGNALS})
