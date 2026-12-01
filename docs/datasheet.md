# GridShedWatch: datasheet

This datasheet answers the questions of *Datasheets for Datasets* (Gebru et al., 2021) for the benchmark as a whole: the event list, the data snapshot, the operator notices and the scorer. It describes benchmark release 1.3.0 (protocol v4.0).

## Motivation

- **Why was it created?** Many methods claim to warn of grid emergencies early, but each is tested on its own events, data and metric, so none can be compared. GridShedWatch fixes a set of real events, a frozen copy of public data and one way of scoring alerts.
- **Who created it?** Sam Heiserman, DataGrip LLC.
- **Funding.** None.

## Composition

- **Events** (`gridshedwatch/events.yaml`). Every firm load shed of at least 250 MW caused by a supply shortfall in a balancing authority that reports to EIA-930, from January 2020 to September 2026, as found in NERC's annual load-shed tables and DOE OE-417 reports. There are 8. Each has an onset time, what kind of record the onset comes from, its size and its sources. Every exclusion is listed with its reason. Events in 2026 stay provisional until NERC's 2027 table.
- **Masked emergencies** (`events.yaml`, `near_miss`). Smaller documented supply emergencies on the benchmark grids, namely EEA 2 or 3 declarations without a qualifying load shed, and load sheds under 250 MW. They are neither scored as events nor counted as false alarms.
- **Grids and data** (`gridshedwatch/snapshot_v2.0/`). Hourly demand, day-ahead demand forecast and net generation from EIA-930 for 48 balancing authorities, January 2019 to October 2026, in UTC, with SHA-256 checksums. Eight had a load shed, and 40 quiet grids had none. A grid is included if at least 90% of its hours are present in 2019 and in 2020 to 2026. Data-quality flags are reported in `quality.csv` but never used to drop a grid; only the coverage rule does, counting the hours that pass the bad-data filter below.
- **Operator notices** (`gridshedwatch/operator_notices.yaml`). Every notice found from each operator in the week before its load shed, with its time, whether it went to the public or only to the industry, and its sources. Only notices the operator itself issued count. Region-wide notices from NERC or a regional entity, and signs found only in later reviews, are listed but not counted.
- **Baseline results** (`results/v4.0/`). The four baselines' alerts in the submission format, the table they give and each threshold, set on 2019.
- **Labels.** The onset times are the only labels. There are no hourly labels.
- **Missing data.** Missing hours are carried forward, so a gap cannot make a signal jump. Values at or below zero, or above twice the 2019 99.9th percentile, are dropped first.
- **Is it a sample?** No. It is every event meeting the rule in the period that public records name. It is small, with 8 events from three storms.
- **Personal or sensitive data.** None. All data are grid totals and public notices.

## Collection

- **EIA-930.** Pulled from the EIA Open Data API in October 2026 (`scripts/pull_eia930.py`). EIA revises its values after release, so the frozen snapshot, not the live API, defines the benchmark.
- **Events and onsets.** From NERC's State of Reliability reports, the FERC-NERC reviews of Winter Storms Uri and Elliott, CAISO's review of August 2020, and operators' own reports and filings. Where the declaration time is not published, the first load-shed directive or request is used.
- **Operator notices.** Collected by hand from operators' reports, filings, news releases and news coverage at the time, each tied to its source.
- **Who collected it?** The author.

## Uses

- **Intended uses.** Testing whether a method that works from public grid data warns of supply-shortfall load sheds a day or more ahead, while counting its false alarms on every grid, with the operators' own notices beside it as context.
- **Not intended.** Estimating how often a method would catch future emergencies, since 8 events are a case series and not a sample. Detecting transmission or distribution failures, which are excluded by design. Ranking methods that differ by about one event. Replacing an operator's own judgment, which draws on far more data.
- **Known limits.**
  - Seven of the 8 events come from two winter storms.
  - Grid totals do not show generator outages or fuel shortages, and an emergency in a small part of a large grid is diluted.
  - Baselines raise alerts only once EIA has published each hour's data, but they see EIA's later revisions, so a replay shows a little more than a method would have seen live.
  - Onsets are not all the same kind of moment.
  - Operator notices were collected only around load sheds, so their false-alarm rate is unknown.
- **Responsible use.** Results should be read with the operators' notices beside them. A warning issued outside an operator's own channels can confuse the public, and a method that does well here has been tested on 8 events only.

## Distribution

- **Where.** <https://github.com/gotham29/gridshedwatch>, with every release archived on Zenodo (concept DOI 10.5281/zenodo.23626223). Everything can be downloaded without an account.
- **License.** Code is MIT. The event list, notices, documentation and results are CC BY 4.0. EIA-930 data are U.S. public domain.

## Maintenance

- **Maintainer.** Sam Heiserman (sam@htm-monitor.com), through issues and pull requests on GitHub.
- **Versioning.** Each release freezes its events, data and scoring, and earlier releases stay reproducible from their tags. A package patch release never changes a score; corrections come in a new benchmark release.
- **New events.** When a new qualifying event happens, I pull and freeze a snapshot within a few days, before most revisions land. The event enters a new release and is scored by the frozen rules against submissions frozen before it.
- **Corrections.** Made in a new release, with the change and its source recorded in the change log.
- **Continuity.** The data, events, scorer and frozen submissions are all public on Zenodo, so anyone can rerun the scores, and any group could carry the prospective test on.
