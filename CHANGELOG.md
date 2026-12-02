# Changelog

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
