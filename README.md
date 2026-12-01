# GridShedWatch

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23626223.svg)](https://doi.org/10.5281/zenodo.23626223) [![tests](https://github.com/gotham29/gridshedwatch/actions/workflows/tests.yml/badge.svg)](https://github.com/gotham29/gridshedwatch/actions/workflows/tests.yml)

**A benchmark for early warning of rolling blackouts (grid load sheds), scored the way forecasters score weather warnings.**

Website: **https://gotham29.github.io/gridshedwatch** (built from this repo by `scripts/build_site.py`).
The story behind it: [Grid emergency warnings don't have a scorecard. So I built one.](https://medium.com/@sheiser1/grid-emergency-warnings-dont-have-a-scorecard-so-i-built-one-0b504dd4e63c) (Medium).
The first results, five methods compared: [Rules, stats, machine learning or a foundation model? Warning of grid blackouts](https://medium.com/@sheiser1/rules-stats-machine-learning-or-a-foundation-model-warning-of-grid-blackouts-e068e8881ab6) (Medium).

Since 2020, US grid operators have had to cut power for lack of supply eight times. The public
was warned beforehand in four of them, and in none of the four during Winter Storm Elliott.
Plenty of methods claim to detect grid trouble early, but there has been no shared test of
whether a warning would actually have come in time. GridShedWatch is that test: every one of
those eight load sheds, public hourly data, and one fixed scoring procedure that any method can
be run through.

**What it shows so far.** Four simple baselines set the bar. Each has its threshold set on 2019,
before any of the events, and raises an alert only once EIA has published the data it uses. One
built on the operators' own day-ahead demand forecast catches 7 of the 8 load sheds, but only 2 a
day or more ahead, since EIA posts each forecast on the morning of the day it covers (given the
same forecasts a day earlier, as the operators have them, it catches all 8, 7 a day ahead). One that watches how much a grid leans on imports catches 4 a day or more ahead,
more than any of its seasonally moved copies, and alerts on half as many of the grids a storm
spared, but misses 3 load sheds. No baseline catches every load shed a day ahead while staying
quiet on the spared grids. That is the open problem.

The idea behind it isn't new. The National Weather Service has
[scored its warnings for decades](https://doi.org/10.1175/waf-d-18-0120.1) on three numbers read
together: how many events were warned in advance, how much notice people got, and how many
warnings were false alarms. GridShedWatch applies that established framework to grid
emergencies.

![What operators announced in the week before each load shed](https://raw.githubusercontent.com/gotham29/gridshedwatch/main/docs/img/operator_notices.png)

Uri and the 2020 California heat wave were forecast days out, and operators climbed a ladder of
notices. Elliott built faster than the forecasts: in all four Elliott events, the public's first
word was the blackout itself. That gap is what an independent warning signal could fill, and
what GridShedWatch measures.

## What's in it

| | |
|---|---|
| **Events** | 8 supply-shortfall load sheds of at least 250 MW, Jan 2020 to Sep 2026, chosen by a stated rule from NERC's annual lists ([docs/events.md](https://github.com/gotham29/gridshedwatch/blob/main/docs/events.md)) |
| **Data** | A frozen snapshot of EIA-930 hourly demand, day-ahead forecast and net generation for 48 balancing authorities, 2019-2026 (the 8 with load sheds, 1 with a Tier 2 case study, and 39 with no qualifying emergency), and the five signals built from it ([gridshedwatch/snapshot_v2.0/](https://github.com/gotham29/gridshedwatch/tree/main/gridshedwatch/snapshot_v2.0)) |
| **Scoring** | `gridshedwatch score-alerts`, protocol v4.0: load sheds caught and how many before the operator's first notice, lead time, false alarms a year on every grid, a skill score against the quiet grids in each storm, and a seasonal chance baseline ([gridshedwatch/verify.py](https://github.com/gotham29/gridshedwatch/blob/main/gridshedwatch/verify.py)) |
| **Status quo** | Every operator notice in the week before each event, with times and sources ([gridshedwatch/operator_notices.yaml](https://github.com/gotham29/gridshedwatch/blob/main/gridshedwatch/operator_notices.yaml)) |
| **Baselines** | The paper's four: random alerts, the forecast baseline, the import baseline and an early-warning indicator, with their alerts in `results/v4.0/alerts/`. The 11 reference methods of earlier releases are still in [gridshedwatch/baselines/](https://github.com/gotham29/gridshedwatch/tree/main/gridshedwatch/baselines/) |
| **Datasheet** | Motivation, composition, collection, intended uses, known biases and maintenance ([docs/datasheet.md](https://github.com/gotham29/gridshedwatch/blob/main/docs/datasheet.md)) |
| **Talk** | Slides on the benchmark and what it shows ([deck/gridshedwatch-talk.pdf](https://github.com/gotham29/gridshedwatch/blob/main/deck/gridshedwatch-talk.pdf)) |

| Event | Grid | Shed at its worst |
|---|---|---|
| Heat wave, Aug 2020 | California (CAISO) | about 1,000 MW |
| Winter Storm Uri, Feb 2021 | Texas (ERCOT) | 20,000 MW |
| Uri | Southwest Power Pool | 2,700 MW |
| Uri | MISO (MISO South) | 700 MW |
| Winter Storm Elliott, Dec 2022 | Tennessee Valley Authority | 3,000 MW |
| Elliott | Duke Energy Carolinas | up to 1,000 MW |
| Elliott | Duke Energy Progress | about 960 MW |
| Elliott | LG&E and KU (Kentucky) | about 300 MW |

## Results

The paper's four baselines, scored by `gridshedwatch score-alerts` (protocol v4.0). The first two
rows are the primary numbers.

| | Random (20 seeds) | Forecast | Import | Early-warning |
|---|---|---|---|---|
| **Caught a day or more ahead** (of 8) | 1.7 | 2 | 4 | 5 |
| moved copies doing as well (of 2,000) | 475 | 279 | 0 | 525 |
| **Skill score** | -0.02 | 0.60 | 0.58 | 0.25 |
| Load sheds caught (of 8) | 2.0 | 7 | 5 | 5 |
| Median lead (h) | 92 | 20 | 64 | 116 |
| Caught before the operator's first notice (of 4) | 0.2 | 0 | 0 | 1 |
| False alarms per year, median / worst grid | 11.6 / 12.3 | 6.9 / 16.2 | 8.8 / 18.6 | 16.0 / 26.5 |
| Every quiet grid alerted in the storms (of 75) | 25% | 25% | 13% | 32% |
| Skill score on the 32 storm-hit quiet grids alone | -0.01 | 0.29 | 0.53 | 0.10 |
| Forecast baseline at about the same rate (caught; a day ahead; skill) | 7; 3; 0.55 | | 7; 3; 0.55 | 7; 5; 0.48 |

Each data-driven baseline gives every hour one score, its percentile among all earlier values since
2019, and an alert starts at the third hour in a row at or above a threshold. It is raised once EIA
has published that hour's data: the day's forecast by 10 a.m. Eastern that day, demand and net
generation by 10 a.m. Eastern the next day. Each threshold is set on 2019 alone, so that the median grid raises 12 alerts that year, and frozen for the run. Random
alerts are placed at random hours, 12 a year on each grid. A notice counts only when the operator
issued it. ERCOT, CAISO, SPP and MISO did before their load sheds, and we found none from the
Elliott operators, so notices are shown as context. The forecast baseline knows the coming weather, so it catches nearly
every load shed, but mostly within a day. Eight load sheds from three storms can show whether a method
carries warning, not rank close methods. The full table, by storm, is in the paper and
`results/v4.0/baselines.csv`.

## Quick start

```bash
pip install gridshedwatch                # or, to work on the code:
git clone https://github.com/gotham29/gridshedwatch && cd gridshedwatch
pip install -e ".[test]"
gridshedwatch info                       # the eight events and their timelines
gridshedwatch score --oprule             # score the built-in operator-style rule
python examples/my_method.py             # scores track template: writes my_scores/
gridshedwatch score my_scores --name "My method"
python examples/my_alerts.py             # alerts track template: writes my_alerts.csv
gridshedwatch score-alerts my_alerts.csv --name "My rule"
```

## Add your method

There are two ways in.

**Scores track** (the controlled comparison of earlier releases, protocol v3.0). Your method says, for every grid, every hour and
each of the five signals, how unusual that signal is now, as a score in [0, 1], using data up to
that hour only. Write the scores in the submission layout (`my_scores/s<seed>/<grid>.csv`, see
[gridshedwatch/submission.py](https://github.com/gotham29/gridshedwatch/blob/main/gridshedwatch/submission.py)) and run `gridshedwatch score`. The
shared rules, the label-free budget step and the scoring are done for you, so your method
cannot be tuned toward the eight events. Template: [examples/my_method.py](https://github.com/gotham29/gridshedwatch/blob/main/examples/my_method.py).

**Scoring alert times** (any method, the paper's protocol). If your method decides on its own when to
raise an alert (a rule, a classifier, a weather-based model, a human forecaster), list when each
alert started, in UTC, one line per alert (add a `seed` column if your method is random). Alerts
should come only from data available at the time. If your method fits parameters, say which period it
was fit on; leave-one-storm-out results are the fairest check. Alerts on one grid that start within 24 hours of
the first alert of a run count as one false alarm (runs do not chain, so an alert renewed every day
counts every day); catches use every alert. Alerts within a week either side of a load shed or a masked emergency on that grid are not
counted as false alarms. Template: [examples/my_alerts.py](https://github.com/gotham29/gridshedwatch/blob/main/examples/my_alerts.py).

```
grid,start_utc
tx,2021-02-09 12:00
duk,2022-12-24 00:00
...
```

Score it:

```
gridshedwatch score-alerts my_alerts.csv --name "My rule"
```

You get load sheds caught (of 8, by storm, and how many before the operator's first notice), the
median lead, false alarms per year (median and worst grid), the share of storm-hit quiet grids
alerted, the seasonal chance baseline, and the forecast baseline at about the same false-alarm rate:

```
Import baseline  (1 seed), protocol v4.0
  primary comparison     4 of 8 caught a day or more ahead; skill 0.58 (grids that shed alerted minus quiet grids alerted in the storm windows); read against the forecast baseline below
  by storm               a day ahead: Aug 2020 heat wave 0, Elliott 1, Uri 3; skill: Uri 0.85, Elliott 0.39
                         ahead on a number only if leading in most storms it covers (2 of 3 a day ahead, both for skill)
  load sheds caught      5 of 8 (Aug 2020 heat wave 0, Elliott 2, Uri 3); 0 of 4 before the operator's first notice, 4 before its first public notice
  median lead            64.0 h
  false alarms per year  median grid 8.8, worst grid 18.6 (psco)
  storm-hit quiet grids  19% alerted (of 32); grids that shed 71%; skill on these alone 0.53
  every quiet grid       13% alerted in the storm windows (of 75)
  seasonal chance        moved copies catch 1.09 on average; share doing as well 0.0005; a day ahead 0.99 on average, 0 of 2,000 as many

  forecast baseline at a similar rate (10.1 false alarms/yr, median grid): caught 7 of 8, 3 a day ahead, 0 before notice, median lead 20 h, worst grid 22.9, skill 0.55
```

List alerts for all 48 grids (`data.grids("2.0")`), since a grid left out counts as raising none.
Format: [gridshedwatch/alerts.py](https://github.com/gotham29/gridshedwatch/blob/main/gridshedwatch/alerts.py).
Earlier protocols, with their fixed alert budget and watch and warning levels, stay available with
`--version`.

![How alerts are scored on grids that shed and on quiet grids, and how the skill score is worked out](https://raw.githubusercontent.com/gotham29/gridshedwatch/main/docs/img/scoring.png)

- Scores track: use the five signals provided (and 2019 for calibration). Alerts track: any data
  available at the time of each alert. Methods that use data beyond the five signals are listed
  separately.
- If your method is random, submit several seeds; results are averaged.
- To add a result to the table, open a pull request with your scores or alerts (or a link to
  them), the code that produced them, the output of `--json`, and short answers on the data used
  and, for the alerts track, which events you looked at while developing
  ([docs/scoring.md](https://github.com/gotham29/gridshedwatch/blob/main/docs/scoring.md#listing-a-result)). Every result is added, including ones
  that beat the reference methods.

## Reproducing the results

```bash
python scripts/paper_table.py                        # the paper's baselines table: results/v4.0/
gridshedwatch score-alerts results/v4.0/alerts/import.csv   # any one baseline, from its alerts
```

Every baseline is recomputed from the frozen snapshot, except random alerts, which are the frozen
v3.0 random alerts (`results/v3.0/methods/random/alerts.csv`) rescored. Earlier releases stay
reproducible from their tags.

## Earlier releases

Release 1.2.0 (protocol v3.0) compared 11 reference methods at a fixed alert budget, with watch and
warning levels. Its table is kept here.

<!-- leaderboard:start -->
| method | watches (of 8) | by chance | p | warnings before onset | median watch lead (h) | quiet grids: median / 90th pct / worst | within budget |
|---|---|---|---|---|---|---|---|
| Gradient-boosted forecaster | 7.2 | 2.21 | 0.0055 | 6 | 43 | 16 / 33 / 63 | yes |
| LSTM forecaster | 6.2 | 1.94 | 0.0055 | 4 | 11 | 12 / 32 / 56 | yes |
| Chronos-Bolt (zero-shot) | 6 | 2.6 | 0.1434 | 1 | 30 | 12 / 32 / 49 | yes |
| HTM (htm-monitor, frozen after 2019) | 6 | 1.7 | 0.0055 | 5 | 62 | 14 / 20 / 29 | yes |
| PatchTST forecaster | 6 | 1.83 | 0.0055 | 5.6 | 12 | 12 / 28 / 47 | yes |
| Operator-style rule | 5 | 2.33 | 0.2549 | 2 | 140 | 12 / 19 / 31 | yes |
| Seasonal z-score | 5 | 0.86 | 0.1434 | 3 | 107 | 13 / 16 / 21 | yes |
| CUSUM | 5 | 1.54 | 0.2549 | 4 | 65 | 12 / 20 / 27 | yes |
| Critical slowing down | 4 | 2.26 | 0.4873 | 1 | 114 | 9 / 14 / 21 | yes |
| Sub-PCA | 2 | 0.78 | 0.4873 | 0 | 73 | 11 / 23 / 28 | yes |
| Random scores | 1 | 1.77 | 0.973 | 0.2 | 65 | 12 / 13 / 14 | yes |

Tier 1 load sheds, mean over seeds. *By chance*: the same alerts moved to random times in the same season; *p*: Holm-corrected over the 11 methods. Listed by watches caught; 8 events cannot rank the leading methods. Weather control (how unusual the grid's own day-ahead forecast is for the season): 8 watches, 1.25 by chance, 3 warnings before onset. Weather control (the grid's own day-ahead forecast level): 3 watches, 0.54 by chance, 0 warnings before onset.
<!-- leaderboard:end -->

```bash
python scripts/fetch_reference.py                    # reference scores (release asset)
python scripts/score_v3.py --jobs 4                  # every reference method, under docs/protocol_v3.md
python scripts/score_v3.py --stats                   # summary.csv, Friedman, leave one storm out
python scripts/leaderboard_md.py                     # the table above
```

The neural methods and HTM are read from their reference scores, since training is not
bit-identical across platforms. HTM's scores come from
[htm-monitor](https://github.com/gotham29/htm-monitor), scored here like any other submission.

## Limits

- Eight load sheds, seven from two storms (Uri and Elliott), so closer to three independent weather
  events than eight. One storm of a new kind could change the picture.
- Hourly balancing-authority totals don't show generator outages or fuel shortages, and an
  emergency in a small part of a large grid is diluted.
- EIA revises its values after release and publishes net generation the next morning, so a method
  using EIA data in real time would see less than a replay shows.
- Onsets are not all the same kind of moment (EEA 3, CAISO's Stage 3, MISO's Max Gen Step 5 or the
  first load-shed directive).
- The status quo covers operators' notices in the week before each load shed, so their false-alarm
  rate is unknown.

GridShedWatch grows as new events happen: each load shed that meets the rule is added in a new
release and scored by the frozen protocol.

## Citation and license

Paper: [10.5281/zenodo.24288272](https://doi.org/10.5281/zenodo.24288272) (preprint). Code DOI: [10.5281/zenodo.23626223](https://doi.org/10.5281/zenodo.23626223) (archived on Zenodo with every release). See [CITATION.cff](https://github.com/gotham29/gridshedwatch/blob/main/CITATION.cff). Code: MIT. Event list, timelines, documentation and results:
CC BY 4.0. EIA-930 data: U.S. public domain ([DATA_LICENSE.md](https://github.com/gotham29/gridshedwatch/blob/main/DATA_LICENSE.md)).
