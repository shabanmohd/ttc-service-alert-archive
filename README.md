# TTC service alert archive

Every TTC service alert rideTO has seen since August 9, 2026, and every
change to each one: disruptions, detours, planned closures, and elevator and
escalator outages. The TTC's own feed shows only what is true right now. When
an alert changes, the old text is gone, and when it ends, the alert
disappears. This archive keeps the history.

**Version 1.5.0 (2026-12-24).** 2026-08-09 to 2026-12-20, 134 days, 7,344
alert records, 19,204 recorded events. A new release comes out every Monday.

Made by rideTO, an independent app for TTC riders (rideto.ca). rideTO is not
the TTC and is not endorsed by the TTC.

## Find what you need

| I want to... | Open |
|---|---|
| Look up or count alerts | [`alerts.csv`](alerts.csv), after reading "Before you count" |
| See how one alert's wording changed | [`revisions.csv`](revisions.csv) |
| See when elevators and escalators were out, and for how long | [`outages.csv`](outages.csv) |
| See which records rideTO filed wrongly | [`corrections.csv`](corrections.csv) |
| Know what a column means | [DATA_DICTIONARY.md](DATA_DICTIONARY.md) |
| Know what the data cannot tell you | [KNOWN_ISSUES.md](KNOWN_ISSUES.md) |
| See the TTC and City data problems rideTO found | [DATA_QUALITY_REGISTER.md](DATA_QUALITY_REGISTER.md) |
| Check that a release is complete and adds up | [`verify.py`](verify.py): see "Check it yourself" |

## Before you count

- **One TTC alert can be several rows.** When the TTC rewords an alert, it can
  get a new row. To count alerts, count each TTC number once: the part of
  `ttc_id` before the hyphen (KNOWN_ISSUES.md, issue 14).
- **A row's duration is not always the length of the disruption.** Use
  `observed_minutes` only where `duration_flags` is empty.
- **Elevators and escalators reuse one row for many outages.** Use
  `outages.csv`, which has one row per outage (KNOWN_ISSUES.md, issue 13).
- **Some ends are not real.** When the TTC's feed failed, every alert seemed to
  end at once. Those rows say `mass_deactivation` (KNOWN_ISSUES.md, issue 3).
- **Some live incidents are filed as planned closures.** Leave out the rows in
  `corrections.csv` when you count planned closures.
- **A quiet period and a gap in collection look the same**
  (KNOWN_ISSUES.md, issue 7).

## Example: the most detoured routes

This counts each TTC alert once per route. It needs Python 3 and nothing else.

```python
import csv
from collections import defaultdict

alerts = defaultdict(set)
with open("alerts.csv", encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if "DETOUR" in row["effects"].split("|"):
            for route in row["affected_routes"].split("|"):
                alerts[route].add(row["ttc_id"].split("-")[0])

for route, numbers in sorted(alerts.items(), key=lambda r: -len(r[1]))[:5]:
    print(route, len(numbers))
```

## Example: which stations had the most elevator outages

```python
import csv
from collections import Counter

with open("outages.csv", encoding="utf-8", newline="") as f:
    elevators = [row for row in csv.DictReader(f) if row["equipment_type"] == "elevator"]

for station, outages in Counter(row["station"] for row in elevators).most_common(5):
    print(station, outages)
```

A station with more elevators has more that can break: `equipment_code` tells
them apart.

## Other ways in

```sh
# Every event of one day
gunzip -c revisions/2026/10/2026-10-15.jsonl.gz | head

# Read an elevator's outages, newest last
grep "Elevator 1Y1L" outages.csv
```

In pandas: `pandas.read_json("alerts.jsonl.gz", lines=True)`. In DuckDB:
`select * from read_json_auto('revisions/*/*/*.jsonl.gz') limit 10;`. The
CSVs are UTF-8; list fields are joined with `|`.

## Check it yourself

You do not have to take rideTO's word for these files. Download the release and
run:

```sh
python3 verify.py
```

It needs Python 3.8 or later, nothing else, and no connection. It checks every
file against its size, row count and checksum, then works out every alert
summary and every outage again from the event rows, by the rules in
KNOWN_ISSUES.md, and compares. Give it another release's folder to check that
one: on 1.4.0 it finds the 96 cut ids that 1.4.1 corrected. It cannot tell you
that a rule is wrong, or that the TTC was.

## What is in it

| File | What it holds |
|---|---|
| `alerts.csv`, `alerts.jsonl.gz` | One summary row per alert record: first and last time seen, how many changes, when it ended. |
| `revisions.csv` | One row per event: a new or changed alert, an elevator or escalator back in service, or an alert leaving the feed. |
| `revisions/YYYY/MM/YYYY-MM-DD.jsonl.gz` | The same rows, one gzipped JSON Lines file per Toronto calendar day. |
| `outages.csv` | One row per elevator or escalator outage: which one, where, when it began and ended, and how long it lasted. |
| `corrections.csv` | Records rideTO filed wrongly, with the values it gives the same words today. |
| `manifest.json` | Coverage, row counts and a SHA-256 checksum for every file. |
| `verify.py` | Checks a release on your own computer. |
| `DATA_DICTIONARY.md` | Every field: type, meaning, example and source. |
| `METHODOLOGY.md` | How the data is collected and processed. |
| `KNOWN_ISSUES.md` | Defects and gaps, with dates. |
| `DATA_QUALITY_REGISTER.md` | The data problems rideTO found in the TTC and City datasets it uses, with evidence and status. |
| `LICENCE.md` | Terms for the TTC data and for rideTO's additions. |
| `CHANGELOG.md` | What changed in each version. |

All times are ISO 8601 with the Toronto UTC offset, for example
`2026-08-10T21:04:16.123-04:00`. `observed_at` is when rideTO saw a change (it
polls every minute), not when the TTC made it. A `deactivated` row (the alert
left the feed) and a `back_in_service` row have no text. `ttc_description`
holds the TTC's own longer description when it says more than the header,
**from 2026-10-18 only**: rideTO did not keep that text before then
(KNOWN_ISSUES.md, issue 12).

## Coverage

- From 2026-08-09 (the first row is 12:32 p.m. Toronto time) to the last day
  named in `manifest.json` (`coverage.last_day`). Every day in between has
  rows.
- TTC only: subway, streetcar, bus, elevators and escalators. No GO Transit,
  UP Express or other agencies.
- Anything before 2026-08-09 is not in the archive and cannot be recovered
  from the TTC feed.
- It does not hold every notice the TTC posts: see "What is left out, and why".

## How often it updates

Weekly, on Mondays. Each version is a snapshot of rideTO's archive table,
which grows with every poll. From 1.2.0 each Monday release adds every
complete day since the previous release, up to the end of the Sunday before
it (Toronto time), so every day it holds is complete. Each version is
listed in CHANGELOG.md with its coverage. Version 1.5.0 runs to the end of
2026-12-20.

A new release adds new daily files and leaves the earlier ones as they were,
with two exceptions. A repeat seen in the new week is counted on the first
row of its run, which can be an earlier day (KNOWN_ISSUES.md, issue 5). And a
correction can change earlier days: 1.4.1 did, once (issue 15). A changed file
gets a new checksum, and CHANGELOG.md says which. The CSVs and
`alerts.jsonl.gz` are rebuilt every time.

## What is left out, and why

rideTO collected the alerts from the TTC's website feed (`alerts.ttc.ca`).
The TTC publishes service alerts as open data in another feed, "TTC
GTFS-Realtime (GTFS-RT) Service Disruptions" (`gtfsrt.ttc.ca`, Open
Government Licence - Toronto). This archive holds only the fields and the
kinds of alert that were found in both.

On 2026-12-01 rideTO read both feeds every two minutes from 12:46 a.m. to
11:01 a.m. (308 readings) and compared the wording of every alert:

| Kind | Wordings also in the open data feed | In this archive |
|---|---|---|
| Disruptions, detours and closures | 20 of 20 | Yes |
| Elevator and escalator outages | 36 of 36 | Yes |
| "Service has resumed" and "back in service" notices | 0 of 24 | No text (see below) |
| Slow zones | 0 of 10 | No |

In a separate reading later that morning, 26 alerts were in both feeds. The
header, the description (`ttc_description` here) and the active period were
the same for all 26.

**What this does not show.** It is about ten hours of one day. Only one or
two of the 20 were planned closures. Both feeds show only the present, so
nobody can check the earlier months this way.

- **Endings.** A `back_in_service` row says when rideTO first saw the notice
  that an elevator or escalator was back. It is rideTO's own observation and
  has no TTC text. Service resumed notices for routes are left out whole.
- **Alerts with only a closing notice.** 354 elevator and escalator alerts
  (343 escalators, 11 elevators) held nothing but a "back in service" notice,
  with no outage row before it. They are left out whole.
- **Station notices.** One station notice is left out: "The public washrooms
  are out of service." at Don Mills (2026-10-13). It is not a service or
  accessibility alert.
- **Slow zones** are left out whole (see the table).
- **Fields.** Left out: the TTC's `lastUpdated` time, the closure windows of
  planned closures and the feed's own time strings. `manifest.json` says
  which build this is (`field_set` `gtfsrt`, `scope` `open-feed`).

## Licence and credit

The TTC's alert text and times are under the Open Government Licence -
Toronto. rideTO's added fields and documentation are under CC BY 4.0, and
`verify.py` is under the MIT licence. Read LICENCE.md before you reuse the data, and keep this credit:

> Contains information licensed under the Open Government Licence – Toronto.
> Source: Toronto Transit Commission.

## How to cite

> rideTO (2026). *TTC service alert archive*, version 1.5.0 [data set].
> Coverage 2026-08-09 to the `coverage.last_day` in manifest.json. Source
> data: Toronto Transit Commission live service alerts. URL:
> https://github.com/shabanmohd/ttc-service-alert-archive

## Contact

Found an error, or have a question? Open an issue in this repository, or write
through rideto.ca. Please include the `revision_id` or `alert_id`.
