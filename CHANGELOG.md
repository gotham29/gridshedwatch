# Changelog

The benchmark version (events, data, rules, scoring) and the package version are separate:
a package patch release never changes a score.


## 1.3.0 (2026-11-28)
- The release scored in the DMLR paper (protocol v4.0). `docs/datasheet.md` rewritten for it.
- The paper's baselines use one plain alert rule (`baselines.alert_starts`, `alerts_frozen`): one
  percentile score an hour, with history from 2019 (`data.timebase(grid, CAL_START)`), and an alert
  at the third hour in a row at or above a threshold set on 2019 alone so that the median grid raises
  12 alerts that year, then frozen for the run. Random alerts are placed at random hours, 12 a year
  on each grid, 20 seeds. `scripts/paper_table.py` and `scripts/forecast_ladder.py` use the rule.
- The operator's first notice counts only notices the operator issued. Region-wide NERC and SERC
  notices and signs found only in later reviews stay in `operator_notices.yaml` but are not
  counted, so 4 load sheds have a notice before onset.
- Alerts are raised when EIA has published the data behind them (`baselines.published`): the day-ahead
  forecast by 10 a.m. Eastern on its own day, demand and net generation by 10 a.m. Eastern the next day.
  This replaces the flat one-day delay; `baselines/imanom.py` no longer shifts its scores.
- The scorer also reports `skill_storm_hit`, the skill score counting only storm-hit quiet grids.
- `scripts/paper_table.py forecast_early`: the forecast baseline given each forecast a day earlier, as
  the operators have it (the paper's sensitivity check).
- The primary numbers are catches a day or more ahead (`caught_day_ahead`, with its seasonal chance
  check via `chance_v3(min_lead=...)`) and the skill score; catches before the operator's notice are
  reported as context.
- Skill and storm-hit checks give quiet grids the whole storm window, from a week before its first
  load shed to its last onset; grids that shed are checked in the week before their own onset.
- Duke Energy Progress West (CPLW) masked for Winter Storm Elliott: rolling blackouts near Asheville
  were reported on Dec 24, 2022. Quiet grid-storm pairs go from 76 to 75 and storm-hit quiet grids
  from 26 to 25; `forecast_ladder.csv` and `results/v4.0/baselines.csv` rebuilt. No catch changes.
- `scripts/paper_table.py` rebuilds the paper's baselines table into `results/v4.0/` (alerts in the
  submission format, and `baselines.csv`); `baselines/imanom.py`, the import baseline, added (it was
  missing from the earlier commit). The scorer also reports how many moved copies catch as many and
  the best copy in each shifted year. README leads with the paper's four baselines; the 1.2.0 table
  moves under Earlier releases.
- Protocol v4.0 (`gridshedwatch/verify.py`), now the default for `score-alerts`: no alert budget; alerts
  within 24 h of the first alert of a run on a grid count as one (runs do not chain); false alarms
  counted on every grid except within a week either side of each load shed or masked emergency; catches by storm and before the operator's first notice; storm-hit quiet grids alerted; and
  the forecast baseline at the same false-alarm rate (`gridshedwatch/forecast_ladder.csv`, built by
  `scripts/forecast_ladder.py`). The scorer prints the primary comparison first (catches before the operator's first notice and
  storm-hit quiet grids alerted, against the forecast baseline at the same rate) and also counts catches
  before the first public notice, with both primary numbers by storm. The primary numbers are now catches before the operator's
  first notice, of the 7 load sheds that had one, and skill (grids that shed alerted minus every
  unmasked quiet grid alerted in the storm weeks), each with the seasonal chance check. ERCOT's Feb 11
  and SPP's Feb 14 2021 news releases added as public notices. Catches use every alert; merging only counts false alarms. The scorer also reports the share of every
  unmasked quiet grid alerted in the storm weeks, with no demand filter. A supply control,
  `baselines/imanom.py` (demand minus net generation against the same hour in the previous four weeks,
  a day late for publication). MISO's Uri cold weather alert, conservative operations and South Region
  advisories added to `operator_notices.yaml` (MISO presentation to the Louisiana PSC). Southern Company's EEA 2 of 2022-12-24 (FERC-NERC Elliott
  report) added as a masked emergency. Earlier protocols stay available with `--version`.
## 1.2.0 (2026-11-16)
- The final release scored in the paper: 48 grids, 8 Tier 1 events, 11 reference methods, the forecast-anomaly control, seasonal chance tests, the selectivity test and the one-day delay check (`results/v3.0`, protocol `docs/protocol_v3.md`). `scipy` is now a core dependency. Requires Python 3.10 or newer (3.9 is end-of-life).
- v2.0 events, grids and scoring (protocol fixed before scoring: `docs/protocol_v2.md`). Two Tier 2
  events (`events.yaml`, `tier2`); 48 grids (`grids.yaml`): the 8 of v1.0 plus every EIA-930
  balancing authority that passes the coverage rule, with the 40 new data files in `snapshot_v2.0`
  (`scripts/build_snapshot.py`, which also writes data-quality flags to `quality.csv`).
  `data.grids()`, `data.event_list()` and `submission.load()` take a `version` (default "1.0", so
  nothing changes for v1.0); `benchmark.evaluate_release` scores a release at the v1.0 operating
  point, with Tier 1 and Tier 2 verified separately and alert burden on every grid;
  `gridshedwatch score DIR --version 2.0` runs it. No v1.0 score changed.
- Four more reference methods in `gridshedwatch.baselines`: a gradient-boosted forecaster
  (LightGBM), PatchTST, Sub-PCA and random scores. Not part of the v1.0 table; they will be
  scored in v2.0.
- `baselines.METHODS` lists every reference method once; `scripts/make_scores.py <method>`
  computes any of them in the submission layout and resumes if stopped.
- `scripts/per_hour_metrics.py`: the reference methods under the usual per-hour metrics (TSB-AD's
  implementation), compared with event-level scoring. Results in `results/v1.0/per_hour/`.
- `scripts/robustness.py`: significance tests between methods, sensitivity to alert budgets and
  windows, the earlier shared-setting comparison, results by storm, and seed ensembles. Results in
  `results/v1.0/robustness/`. `benchmark.evaluate`, `sweep` and `operating_point` take optional
  `budget` and `window` arguments for this; the defaults are the v1.0 settings.
  No v1.0 score changed.
- Scoring handles several events per grid: `data.event_list()` lists events (v1.0: one per grid,
  id = grid), alerts are verified against every event in their grid, and alert counts and false
  alarms are counted once per grid. `evaluate` and `evaluate_alerts` take an optional `events`
  list. A full rerun reproduces every v1.0 results file byte for byte.

## 1.1.2 (2026-10-25)
- `data.bounds_2019()` returns frozen v1.0 values shipped in the snapshot
  (`snapshot_v1.0/bounds_2019.json`). Recomputing them gave a 0.01 difference on two grids under
  some platforms, where a percentile falls exactly on a rounding boundary; methods that use them
  as fixed scales (htm-monitor's encoders) now get identical inputs everywhere. No score changed.

## 1.1.1 (2026-10-24)
- Published on PyPI: `pip install gridshedwatch`. Releases publish automatically
  (`.github/workflows/publish.yml`, PyPI trusted publishing).
- DOI (Zenodo, all versions): 10.5281/zenodo.23626223. Benchmark datasheet: `docs/datasheet.md`.
- `scripts/reproduce_v1.py` also writes the alerts-track files. README links made absolute so
  they work on PyPI. No score changed.

## 1.1.0 (2026-10-24)
- Alerts track: `gridshedwatch score-alerts FILE` scores any method's watch and warning start
  times (`gridshedwatch/alerts.py`), at the same budget plus a per-grid cap of 3x the budget.
  Template: `examples/my_alerts.py`.
- The five reference methods' alerts are published in `results/v1.0/alerts/`; scoring them
  reproduces the v1.0 table exactly (`tests/test_alerts.py`). `gridshedwatch score --alerts-out`
  writes any scores-track method's alerts in that format.
- No v1.0 setting or score changed.
- Website at https://gotham29.github.io/gridshedwatch (`docs/index.html`, built by
  `scripts/build_site.py` from `results/v1.0/` and the event files). No score changed.

## 1.0.1 (2026-10-23)
- Packaging fix: the EIA-930 snapshot now ships inside the package
  (`gridshedwatch/snapshot_v1.0/`), so a regular `pip install` works outside the repo. No data,
  rule or score changed; the snapshot checksums are identical.
- CI: a job that installs the package normally and runs it from outside the repo.

## 1.0.0 (2026-10-23)
- Benchmark v1.0: 8 events, EIA-930 snapshot 2019-2026, shared watch/warning rules,
  weather-service-style scoring, five reference methods. Reference scores are attached to the
  v1.0.0 GitHub release.
