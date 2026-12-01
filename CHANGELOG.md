# Changelog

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
