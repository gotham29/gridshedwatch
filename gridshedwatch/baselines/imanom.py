"""Supply control: how much the grid leans on imports for the time of year: demand minus net generation,
minus the median of the same hour in the previous four weeks (the rule the seasonal signals use), as a
causal percentile, for every signal. Moved a day later, since EIA publishes net generation the next
morning. Deterministic."""
import pandas as pd

from .. import data
from ..config import SEASONAL_LAGS, SIGNALS
from . import to_p

DELAY_H = 24


def scores(grid: str, start=data.RUN_START) -> pd.DataFrame:
    w = data.clean_eia930(grid)
    x = (w["D"] - w["NG"]).asfreq("h").reindex(data.timebase(grid, start)["timestamp"]).ffill()
    base = pd.concat([x.shift(L) for L in SEASONAL_LAGS], axis=1).median(axis=1)
    p = pd.Series(to_p((x - base).fillna(0).to_numpy(float))).shift(DELAY_H).fillna(0).to_numpy()
    return pd.DataFrame({f"p_{f}": p for f in SIGNALS})
