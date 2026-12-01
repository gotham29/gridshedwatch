"""Build the GridShedWatch website (docs/index.html) from the paper's results and the event files.

    python scripts/build_site.py

Everything the page shows comes from results/v4.0/ (written by scripts/paper_table.py) and the
package's events.yaml and operator_notices.yaml; the layout lives in scripts/site_template.html.
The scoring figure docs/img/scoring.png is the paper's Figure 1. The link-preview image
docs/og.png is a screenshot of scripts/og/card.html at 1200x630 (update its numbers by hand if the
results change).
"""
import json
from pathlib import Path

import pandas as pd

from gridshedwatch import benchmark, data, verify

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "v4.0"
H = pd.Timedelta(hours=1)
PAPER = "https://doi.org/10.5281/zenodo.24288272"

COLS = [("random", "Random (20 seeds)"), ("forecast", "Forecast"), ("import", "Import"),
        ("csd", "Early-warning"), ("forecast_early", "Forecast a day earlier")]


def fmt(x, d=None):
    if pd.isna(x):
        return "–"
    x = float(x)
    s = f"{x:.{d}f}" if d else (str(int(x)) if x == int(x) else f"{x:g}")
    return s.replace("-", "−")


def table():
    b = pd.read_csv(RES / "baselines.csv", index_col=0)
    rows = [  # label, cell for one baseline, primary?
        ("Caught a day or more ahead (of 8)", lambda r: fmt(r.caught_day_ahead), True),
        ("moved copies doing as well (of 2,000)", lambda r: fmt(r.chance_day_ahead_as_many), False),
        ("Skill score", lambda r: fmt(r.skill, 2), True),
        ("Load sheds caught (of 8)", lambda r: fmt(r.caught, 1) if r.seeds > 1 else fmt(r.caught), False),
        ("Median lead (h)", lambda r: fmt(r.median_lead_h), False),
        ("Caught before the operator's first notice (of 4)", lambda r: fmt(r.caught_before_notice), False),
        ("False alarms per year, median / worst grid", lambda r: f"{fmt(r.fa_median)} / {fmt(r.fa_worst)}", False),
        ("Quiet grids alerted in the storms (of 75)", lambda r: f"{fmt(r.storm_quiet_all_alerted_pct)}%", False),
        ("Skill score on the 32 storm-hit quiet grids alone", lambda r: fmt(r.skill_storm_hit, 2), False),
    ]
    return {"cols": [n for _, n in COLS],
            "rows": [{"label": lab, "primary": p, "cells": [f(b.loc[c]) for c, _ in COLS]} for lab, f, p in rows]}


def leads():
    """Hours of lead on each load shed for each single-run baseline (None if missed)."""
    t1, near, grids, _, _ = verify.setup()
    out = {}
    for code, _ in COLS[1:4]:
        alerts = verify.read(RES / "alerts" / f"{code}.csv")
        raw = {}
        for k, rows in alerts.items():
            by = {}
            for g, t in rows:
                by.setdefault(g, []).append(pd.Timestamp(t))
            for g in grids:
                raw[(k, g)] = sorted(set(by.get(g, [])))
        ev, _ = benchmark.verify_v3(raw, "watch", t1, near)
        out[code] = {x.grid: (round(float(x.lead_h)) if x.caught else None) for _, x in ev.iterrows()}
    return out


def local_str(on, tz):
    t = on.tz_localize("UTC").tz_convert(tz)
    h = t.strftime("%I").lstrip("0") + t.strftime(":%M") + (" a.m." if t.hour < 12 else " p.m.")
    return f"{t.strftime('%b')} {t.day} {t.year}, {h} {t.tzname()}"


def first(notices, on, public):
    """Hours before onset of the operator's first notice in the week before (public ones only if asked)."""
    h = [(on - pd.Timestamp(x["utc"])) / H for x in notices
         if x.get("by", "operator") == "operator" and (x.get("public") or not public)]
    h = [x for x in h if 0 < x <= 168]
    return round(max(h)) if h else None


def events():
    ev, notes = data.events(), data.operator_notices()
    out = []
    for g, e in ev.items():
        on = data.onset(g)
        n = notes[g]
        out.append({
            "grid": g, "name": e["grid"], "storm": e["storm"], "title": n["title"], "when": n["when"],
            "tagline": n["tagline"], "shed_mw": e["max_shed_mw"],
            "onset_local": local_str(on, e["local_tz"]),
            "first_any": first(n["notices"], on, False), "first_public": first(n["notices"], on, True),
            "notices": [{"h": round((pd.Timestamp(x["utc"]) - on) / H, 1), "label": x["label"],
                         "by": x.get("by", "operator"), "public": bool(x.get("public")),
                         "approx": bool(x.get("approx"))} for x in n["notices"]
                        if x.get("by", "operator") == "operator"],
        })
    return out


def main():
    payload = {"table": table(), "leads": leads(), "lead_cols": [[c, n] for c, n in COLS[1:4]], "events": events()}
    tpl = (ROOT / "scripts" / "site_template.html").read_text().replace("__PAPER__", PAPER)
    html = tpl.replace("/*__DATA__*/null", json.dumps(payload, separators=(",", ":")))
    (ROOT / "docs" / "index.html").write_text(html)
    (ROOT / "docs" / ".nojekyll").write_text("")
    print("wrote docs/index.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
