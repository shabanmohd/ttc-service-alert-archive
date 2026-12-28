# Changelog

## 1.6.0 (2026-12-28)

- Coverage extended by seven days, to the end of 2026-12-27 (677 rows,
  collected and built exactly as in 1.5.1).
- Earlier rows: all 19,204 rows of 1.5.1 are unchanged. Every daily file of
  1.5.1 keeps its checksum.
- `alerts.*`: 240 new alerts, and 94 earlier alerts changed by the new days:
  13 that were active at the end of 1.5.1 have ended, 4 that had ended came
  back and are active again, and 77 got another row.
- Alerts with no recorded end: still 32 (KNOWN_ISSUES.md, issue 11). Every
  alert that would be called `active` was checked again against rideTO's
  live table just after the snapshot; none of the 11 had left the feed.
- Documents: counts refreshed for the new days. LICENCE.md now names version
  1.6.0; its terms are unchanged.

## 1.5.1 (2026-12-24)

A correction. Same alerts, same rows and same days as 1.5.0: no value in
`alerts.*`, `revisions.*` or `outages.csv` changed, and every daily file keeps
its checksum. An audit of 1.5.0 found the first two problems.

- **How to count "No service" alerts is corrected** (KNOWN_ISSUES.md, issue
  14). The instructions looked only at rows filed as live alerts and forgot the
  live incidents filed as planned closures, so they missed 14 alerts on Line 5
  (75, should be 89) and 18 on Line 6 (55, should be 73). Lines 1, 2 and 4 are
  not affected. README.md now has an example that applies `corrections.csv`. If
  you counted Line 5 or 6, please run it again.
- **`corrections.csv` has 5 more rows (86, was 81).** They are planned subway
  work filed as live alerts, because the TTC called it "tunnel improvements"
  (Line 1, 3 nights in November) or "infrastructure upgrades" (Line 2, December
  19). The new `reason` is `planned_work_filed_as_live`. The 81 earlier rows
  are the same, and the published rows keep their values.
- **`verify.py` checks more.** It now notices a missing column, a row with too
  many or too few cells, a correction listed twice, wrong coverage dates, and a
  required file missing from the manifest too. A file it cannot read is a
  failed check, not a crash. It also reads the releases before 1.1.1.
- **Clearer documents.** What identifies an elevator or escalator, where a code
  comes from (issue 13), why one alert for "504 King" is filed under route 304
  (issue 8), what is not in the archive, and what a "complete" day does not
  promise.
- `manifest.json`: `generated_at` is in UTC again (1.5.0 gave it in Toronto
  time). `schema_version` is still 4.

## 1.5.0 (2026-12-24)

Two new files. Same alerts, same rows and same days as 1.4.1: no value in
`alerts.*`, `revisions.*` or `corrections.csv` changed, and every daily file
keeps its checksum.

- **New file: `outages.csv`.** One row for each time an elevator or escalator
  was out: which one, at which station, when it began and ended, and how long
  it lasted in the TTC's feed (DATA_DICTIONARY.md). It holds 3,440 outages.
  Rows with no known start, and rows where the TTC's feed failed during the
  outage, say so in `duration_flags`.
- **New file: `verify.py`.** Run `python3 verify.py` to check a release
  yourself. It checks each file's size, row count and checksum, and works every
  alert summary and every outage out again from the event rows. On 1.4.0 it
  finds the 96 cut ids that 1.4.1 corrected. It is under the MIT licence
  (LICENCE.md, part 3); the terms for the data are unchanged.
- **Elevator outages are counted better** (KNOWN_ISSUES.md, issue 13). Counting
  by `alert_id`, as issue 13 said before, split an outage when it left the feed
  for a minute, and counted some endings twice. By elevator there are 853
  outages with a start and an end (was 871) and 11 with no recorded start (was
  86). Half still end within 2.7 hours; 90% end within 16.8 hours (was 16.3),
  or 13.4 hours without the outages the feed failed during.
- `manifest.json`: `schema_version` is 4 (was 3), with `outage_fields` and
  `stats.outages`.

## 1.4.1 (2026-12-24)

A correction. Same alerts, same rows and same days as 1.4.0 (7,344 alerts,
19,204 rows, to the end of 2026-12-20). A review of 1.4.0 found the first
problem below.

- **`ttc_id` is whole again on 46 alerts (96 rows).** When the TTC sends one
  item per branch it numbers them `77646`, `77646-1`, `77646-2`. The archive
  kept only what came after the hyphen, so those alerts read `1` or `2`, and
  grouping by `ttc_id` put unrelated disruptions together. If you grouped or
  joined on `ttc_id`, please run it again (KNOWN_ISSUES.md, issue 15).
- 42 of the 134 daily files therefore have new checksums. No other value in
  any earlier row changed.
- **New column in `alerts.*`: `duration_flags`.** It says when
  `observed_minutes` is not how long the disruption lasted: 7 alerts with an
  unknown start, 4 whose end was a feed outage, and 628 that ended and came
  back (608 of them elevators and escalators). One alert can have two flags.
- **New file: `corrections.csv`.** The 81 rows rideTO filed as planned closures
  although they describe something happening at the time. 78 were already in
  KNOWN_ISSUES.md, issue 8; 3 are new. The rows themselves are unchanged.
- **How to count alerts** is now written down (KNOWN_ISSUES.md, issue 14): one
  TTC alert can be several rows, so count TTC numbers, not rows.
- README.md is rewritten to start with what you can do with the data.
  LICENCE.md names version 1.4.1 and `corrections.csv`; its terms are
  unchanged.
- `manifest.json`: `schema_version` is 3 (was 2), with `correction_fields` and
  `stats.corrections`.

## 1.4.0 (2026-12-21)

- Coverage extended by seven days, to the end of 2026-12-20 (891 rows,
  collected and built exactly as in 1.3.0).
- Earlier rows: all 18,313 rows of 1.3.0 are unchanged but one: revision
  33659 (a planned closure first posted 2026-12-12) now has `repeats_folded`
  3 (was 0), for identical repeats seen in the new days (KNOWN_ISSUES.md,
  issue 5). The file for 2026-12-12 therefore has a new checksum; the other
  126 daily files of 1.3.0 keep theirs.
- `alerts.*`: 300 new alerts, and 139 earlier alerts changed by the new
  days: 5 that were active at the end of 1.3.0 have ended, 5 that had ended
  came back and are active again, and 129 got another row.
- Alerts with no recorded end: still 32 (KNOWN_ISSUES.md, issue 11). Every
  alert that would be called `active` was checked again against rideTO's
  live table just after the snapshot; none of the 20 had left the feed.
- Documents: counts refreshed for the new days. LICENCE.md now names version
  1.4.0; its terms are unchanged.

## 1.3.0 (2026-12-14)

- Coverage extended by six days, to the end of 2026-12-13 (928 rows,
  collected and built exactly as in 1.2.0).
- Earlier rows: all 17,385 rows of 1.2.0 are unchanged but one: revision
  31862 (a planned closure first posted 2026-12-06) now has `repeats_folded`
  3 (was 0), for identical repeats seen in the new days (KNOWN_ISSUES.md,
  issue 5). The file for 2026-12-06 therefore has a new checksum; the other
  120 daily files of 1.2.0 keep theirs.
- `alerts.*`: 358 new alerts, and 105 earlier alerts changed by the new
  days: 12 that were active at the end of 1.2.0 have ended, 1 that had ended
  came back and is active again, and 92 got another row.
- Alerts with no recorded end: still 32 (KNOWN_ISSUES.md, issue 11). Every
  alert that would be called `active` was checked again against rideTO's
  live table just after the snapshot; none of the 13 had left the feed.
- Documents: counts refreshed for the new days. LICENCE.md now names version
  1.3.0; its terms are unchanged.

## 1.2.0 (2026-12-08)

- **Weekly from now on.** The archive now updates every Monday, each release
  adding the previous complete week (README.md, "How often it updates").
- Coverage extended by six days, to the end of 2026-12-07 (809 rows,
  collected and built exactly as in 1.1.0).
- Earlier rows: all 16,576 rows of 1.1.0 are unchanged but one. Revision
  29558 (a planned closure posted 2026-11-27) now has `repeats_folded` 4
  (was 1), for three identical repeats seen on 2026-12-02 and 2026-12-03
  (KNOWN_ISSUES.md, issue 5). The file for 2026-11-27 therefore has a new
  checksum; the other 114 daily files of 1.1.0 keep theirs.
- `alerts.*`: 303 new alerts, and 100 earlier alerts changed by the new
  days: 10 that were active at the end of 1.1.0 have ended, 5 elevator and
  escalator alerts that had ended came back and are active again, and 85
  got another row.
- Alerts with no recorded end: still 32 (KNOWN_ISSUES.md, issue 11). Every
  alert that would be called `active` was checked again against rideTO's
  live table just after the snapshot; none of the 18 had left the feed.
  rideTO's database now holds an inferred end row for each of the 32. Those
  ends were not observed, so they are left out and counted in the new
  `stats.inferred_ends_left_out`.
- `manifest.json`: `stats.repeats_folded_published` and
  `stats.repeats_folded_including_dropped` now come from rideTO's builder
  (1.1.1 had added them by hand).
- Documents: counts refreshed for the new days (README.md; KNOWN_ISSUES.md
  issues 4, 5, 9, 11, 12 and 13; DATA_DICTIONARY.md; METHODOLOGY.md).
  LICENCE.md now names version 1.2.0; its terms are unchanged.

## 1.1.1 (2026-12-04)

Documents and manifest only. **No data changes**: every data file
(`revisions/`, `alerts.*`, `revisions.csv`) is byte for byte the same as in
1.1.0 and keeps its checksum.

- KNOWN_ISSUES.md, new issue 13: 192 of the 203 elevator ids are built from
  the elevator's code and station, so one id holds every outage of that
  elevator. `observed_minutes` and `ended_at` in `alerts.*` measure the id,
  not an outage: median 854 hours for elevators, against a median outage of
  2.7 hours (90% within 17.2 hours; 749 outages at 80 stations, 71 more with
  an unknown start, 3 open). The issue says how to measure outages from the
  revision rows, and that 674 of 2,167 escalator outages with an end have an
  unknown start.
- KNOWN_ISSUES.md, issue 9: corrected. It said elevator and escalator ids
  are built from the content; that is true only for escalators and 11
  elevators.
- KNOWN_ISSUES.md, issue 5: explains the two totals of folded repeats.
- README.md: a fourth trap under "Start here" (use the revision rows for
  elevator and escalator durations); "What is left out" now lists the 348
  elevator and escalator alerts that held only a "back in service" notice
  and the one station notice, which METHODOLOGY.md already counted.
- DATA_DICTIONARY.md: `first_observed_at`, `ended_at` and `observed_minutes`
  are per id, not per outage. `active_period_start` and `active_period_end`
  now say what this build holds: null on every planned closure, set on 3,060
  service alert rows from 2026-09-30 (the start) and 204 (the end).
- manifest.json: rebuilt with rideTO's builder from the 1.1.0 inputs. It now
  lists DATA_QUALITY_REGISTER.md and the current README.md checksum (README
  had been edited after the 1.1.0 build). `dataset_version` is 1.1.1.
  `stats.repeats_folded` (2,558) is renamed
  `stats.repeats_folded_including_dropped`, and the new
  `stats.repeats_folded_published` (1,602) matches the files.
  `generated_at` is still the time the data files were built.

## 1.1.0 (2026-12-02)

- **New field `ttc_description`** on revision rows (`schema_version` 2): the
  TTC's own description of the alert, which rideTO's poller never stored.
  It is recovered from rideTO's raw copies of the feed, kept since
  2026-10-18 00:20 Toronto time, and attached only to rows matched to a raw
  copy with certainty. **Before 2026-10-18 it is always empty**: that text
  was never kept and cannot be recovered. 91 rows have one. KNOWN_ISSUES.md,
  issue 12, says how rows are matched, which are left empty and why.
- `description_text` is unchanged. It was always a copy of the header (the
  data dictionary now says so); use `ttc_description` for the TTC's text.
- Coverage extended by one day, to the end of 2026-12-01 (234 rows, collected
  and built exactly as in 1.0.0).
- Every daily file is rewritten, because every row has the new field, so the
  1.0.0 checksums no longer match. All other values of the 16,342 rows of
  1.0.0 are unchanged, with one exception: revision 29558 (a planned closure
  posted 2026-11-27) now has `repeats_folded` 1, for an identical repeat
  seen on 2026-12-01.
- `alerts.*`: 100 new alerts, and 24 earlier alerts changed by the new day:
  8 that were active at the end of 1.0.0 have ended, 2 elevator alerts that
  had ended came back and are active again, and 14 got another row.
- KNOWN_ISSUES.md counts refreshed for the new day (issues 4 and 5); new
  issue 12.

## 1.0.0 (2026-12-01)

First public version.

- Coverage: 2026-08-09 to the `coverage.last_day` in manifest.json.
- One row per revision or deactivation, daily JSON Lines files by Toronto
  date, a per-alert summary, CSV copies and a manifest with SHA-256 checksums.
- Times are ISO 8601 with the Toronto offset.
- Corrected the A1 times of rows written before 2026-08-11 01:06 UTC
  (revision ids up to 1012; KNOWN_ISSUES.md, issue 1). The fields it
  affected are not in the `gtfsrt` build.
- Folded exact repeat revisions into one row (`repeats_folded`, issue 5).
- Flagged feed-outage deactivations (`mass_deactivation`, issue 3).
- TTC only. No GO Transit or UP Express data.
- Published as the `gtfsrt` field set and the `open-feed` scope: only fields
  and kinds of alert also found in the TTC's GTFS-RT open data feed. Service
  resumed notices, slow zones and station notices are left out (README.md).
- 32 alerts whose end was never recorded are marked `end_not_recorded`
  (KNOWN_ISSUES.md, issue 11).
