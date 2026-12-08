# TTC service alert archive (rideTO)

A record of the TTC's service disruptions, detours, planned closures and
elevator and escalator outages that rideTO saw in the TTC's live alerts feed,
and every change rideTO saw to each of them, from 2026-08-09 onward. The
TTC's feed shows only what is true right now: when an alert changes, the old
text is gone, and when it ends, the alert disappears. This archive keeps the
history. It does not hold every notice the TTC posts: see "What is left out".

Status: **version 1.2.0 (2026-12-08).** See LICENCE.md before you reuse it,
and CHANGELOG.md for what changed since 1.0.0.

## Start here

- Open `alerts.csv` (one row per alert) or `revisions.csv` (one row per
  change) in a spreadsheet, or read the `.jsonl.gz` files in code.
- Read KNOWN_ISSUES.md before counting anything. Four traps: an alert that
  "ends" during a feed outage did not really end (`mass_deactivation`), quiet
  periods and polling gaps look the same, some `scheduled` rows are live
  Line 5 and 6 incidents, and `observed_minutes` in `alerts.csv` is not how
  long an elevator or escalator was out. One elevator keeps one `alert_id`
  across all its outages, so for elevator or escalator durations use the
  revision rows, not `alerts.csv` (KNOWN_ISSUES.md, issue 13).
- Licence in one line: the TTC's alert text and times are under the Open
  Government Licence - Toronto, rideTO's added fields and docs under CC BY
  4.0. Credit lines are in LICENCE.md and below.

## Who made it

rideTO, an independent app for TTC riders (rideto.ca). rideTO is not the TTC
and is not endorsed by the TTC. The alert text and times come from the
Toronto Transit Commission. The parsed fields, the corrections and this
documentation are rideTO's work.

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
- **Alerts with only a closing notice.** 349 elevator and escalator alerts
  (340 escalators, 9 elevators) held nothing but a "back in service" notice,
  with no outage row before it. They are left out whole.
- **Station notices.** One station notice is left out: "The public washrooms
  are out of service." at Don Mills (2026-10-13). It is not a service or
  accessibility alert.
- **Slow zones** are left out whole (see the table).
- **Fields.** Left out: the TTC's `lastUpdated` time, the closure windows of
  planned closures and the feed's own time strings. `manifest.json` says
  which build this is (`field_set` `gtfsrt`, `scope` `open-feed`).

## What is in it

| File | What it holds |
|---|---|
| `revisions/YYYY/MM/YYYY-MM-DD.jsonl.gz` | One row per event (a new or changed alert, an elevator or escalator back in service, or an alert leaving the feed), one gzipped JSON Lines file per Toronto calendar day, grouped in month folders. |
| `alerts.jsonl.gz` | One summary row per alert: first and last time seen, how many changes, when it ended. |
| `revisions.csv` | Every row of the daily files in one CSV, for spreadsheets. |
| `alerts.csv` | The per-alert summary as CSV. |
| `manifest.json` | Coverage, row counts and a SHA-256 checksum for every file. |
| `DATA_DICTIONARY.md` | Every field: type, meaning, example and source. |
| `METHODOLOGY.md` | How the data is collected and processed. |
| `KNOWN_ISSUES.md` | Defects and gaps, with dates. Read this before drawing conclusions. |
| `DATA_QUALITY_REGISTER.md` | The data problems rideTO found in the TTC and City datasets it uses, with evidence and status. |
| `LICENCE.md` | Terms for the TTC data and for rideTO's additions. |
| `CHANGELOG.md` | What changed in each version. |

All times are ISO 8601 with the Toronto UTC offset, for example
`2026-08-10T21:04:16.123-04:00`. A `deactivated` row has no text: it only
says the alert left the feed. A `back_in_service` row has no text
either. `ttc_description` holds the TTC's own longer description when it says
more than the header, **from 2026-10-18 only**: before that date it is always
empty, because rideTO did not keep that text (KNOWN_ISSUES.md, issue 12). `observed_at` is when rideTO saw a change (it polls every minute), not
when the TTC made it.

## Coverage

- From 2026-08-09 (the first row is 12:32 p.m. Toronto time) to the last day
  named in `manifest.json` (`coverage.last_day`). Every day in between has
  rows.
- TTC only: subway, streetcar, bus, elevators and escalators. No GO Transit,
  UP Express or other agencies.
- Anything before 2026-08-09 is not in the archive and cannot be recovered
  from the TTC feed.

## How often it updates

Weekly, on Mondays. Each version is a snapshot of rideTO's archive table,
which grows with every poll. From 1.2.0 each Monday release adds every
complete day since the previous release, up to the end of the Sunday before
it (Toronto time), so every day it holds is complete. 1.2.0 itself runs
through Monday 2026-12-07; the release on 2026-12-14 adds Dec 8 to 13. Each version is listed in CHANGELOG.md with
its coverage. Version 1.2.0 runs to the end of 2026-12-07.

A new release adds new daily files and leaves the earlier ones as they were,
with one exception: a repeat seen in the new week is counted on the first
row of its run, which can be an earlier day (KNOWN_ISSUES.md, issue 5). That
day's file then gets a new checksum, and CHANGELOG.md names it. The CSVs and
`alerts.jsonl.gz` are rebuilt every time.

## Quick start

```sh
# All revisions for one day
gunzip -c revisions/2026/10/2026-10-15.jsonl.gz | head

# Check the files against the manifest
shasum -a 256 alerts.csv   # compare with manifest.json files[].sha256
```

In Python: `pandas.read_json("alerts.jsonl.gz", lines=True)`, or open
`alerts.csv` in a spreadsheet. In DuckDB:
`select * from read_json_auto('revisions/*/*/*.jsonl.gz') limit 10;`. The CSVs are UTF-8; list fields are joined
with `|`.

## How to cite

> rideTO (2026). *TTC service alert archive*, version 1.2.0 [data set].
> Coverage 2026-08-09 to the `coverage.last_day` in manifest.json. Source
> data: Toronto Transit Commission live service alerts. URL:
> https://github.com/shabanmohd/ttc-service-alert-archive

Also keep the TTC credit: "Contains information licensed under the Open
Government Licence – Toronto." (LICENCE.md).

## Contact

Questions and corrections: open an issue in this repository, or write through
rideto.ca. If you find an error, please
include the `revision_id` or `alert_id`.
