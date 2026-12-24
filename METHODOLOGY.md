# Methodology

## Collection

1. **Source.** The TTC's live alerts feed,
   `https://alerts.ttc.ca/api/alerts/live-alerts`, the JSON behind
   ttc.ca/service-alerts. It lists the alerts in effect right now. It has no
   history: a changed alert replaces the old text, and an ended alert simply
   disappears.
2. **Polling.** rideTO's `poll-alerts` function reads the feed once a minute
   (a scheduled database job). Each poll turns every feed item into an alert
   row with a stable rideTO `alert_id` and parsed fields (category, effect,
   affected routes, closure window).
3. **Revisions.** A row is added to the archive table `alert_revisions` when
   an alert's content is new or different from its last archived revision
   (compared by a hash of the content, which leaves out the TTC's
   `lastUpdated` time). This is a `revision` event.
4. **Deactivations.** When an alert that was active is missing from the
   feed, a `deactivated` event is added. Since the night of 2026-09-24
   (Toronto time) an alert only
   counts as gone when the part of the feed that would carry it actually
   arrived; before that, a failed fetch could end every alert at once
   (KNOWN_ISSUES.md, issue 3).
5. **Retention.** `alert_revisions` is append-only. Rows are never edited or
   deleted. This dataset is built from a read-only copy of it. On 2026-12-06
   rideTO added end rows with an inferred time (marked `inferred_from`) for
   alerts whose end was never recorded; they are not observations and are
   left out (KNOWN_ISSUES.md, issue 11).
6. **Raw copies.** Since 2026-10-18 00:20 Toronto time each poll also keeps
   every distinct feed item exactly as the TTC sent it (table
   `alert_capture`: one row per distinct item, with when it was first and
   last seen and which `alert_id` the poll stored it as). The poll never
   stored the item's `description`; `ttc_description` comes from these
   copies.

### What `observed_at` means

`observed_at` is the moment rideTO's poll wrote the row: the time rideTO saw
the change, not the time the TTC made it. With a poll every minute it is
usually within about a minute of the change. For a `deactivated` event it is
the first poll in which the alert was missing. The TTC's own time
(`lastUpdated`) is not in this build.

## Processing (rideTO's transform)

The transform is `scripts/archive-public/transform.mjs` in rideTO's private
repository, with tests in `transform.test.js`. The same input always gives
the same files, byte for byte.

1. **Snapshot cut.** Rows observed before Toronto midnight at the start of
   the snapshot day (`manifest.json` `coverage.until_exclusive`), so the last
   day runs to its midnight.
2. **Time fix.** The TTC feed writes Toronto local time with a `Z` (UTC)
   suffix. rideTO's stored values are real instants, except in the first two
   days, when two fields were stored wrong (KNOWN_ISSUES.md, issue 1); those
   rows are corrected and marked `a1_corrected`. Every time is then written
   as ISO 8601 with the Toronto offset, and the TTC's original string is
   rebuilt beside it in a `*_raw` field.
3. **Repeats folded.** A `revision` whose content is identical to the
   alert's previous event, itself a revision, adds nothing. It is dropped and
   counted in `repeats_folded` on the first row of the run. A changed
   `lastUpdated` alone does not make a row new. Deactivations are never
   folded.
4. **Feed outages flagged.** A poll that deactivated 20 or more alerts at
   once is marked `mass_deactivation` on each of those rows. Every such poll
   in this archive was a failed or empty fetch, not the TTC ending alerts.
5. **Per-alert summary.** `alerts.*` groups each alert's published rows: the
   first and last row, counts, whether the last event is a deactivation, and
   why its duration may be wrong (`duration_flags`).
6. **Field set.** The `gtfsrt` build (`--gtfsrt-fields`) keeps only fields
   with a GTFS-RT equivalent (README.md). It empties the closure windows of
   `scheduled` alerts before step 3, so revisions that differed only in
   left-out fields fold into one row, comparing the kept fields rather than
   `content_hash`.
7. **Scope.** With `--open-feed-scope` (this build), service resumed notices,
   slow zones and station notices are dropped. An elevator or escalator
   notice that only says "back in service" becomes a `back_in_service` event
   without text; the row for that notice leaving the feed is dropped, and so
   are 354 alerts that held nothing else. Feed outages (step 4) are found
   before this step, over all alerts. One planned closure row (19978) has no
   `description_text`, because it differed from the header.
8. **TTC description.** Each revision row (with the repeats folded into it)
   gets the description of the raw copies that were in the feed while it
   was the alert's latest version: same `alert_id` (as stored by the poll,
   and rebuilt from the raw item with the poll's own rules; both must
   agree), exactly the same header (the poll keeps the first 500
   characters), first seen in the row's own poll or, when the row's change
   made no new raw copy, an earlier copy still in the feed then. The text is
   trimmed and left out when it only repeats the header. A row is left
   empty when no copy qualifies, when its copies disagree, and always before
   2026-10-18 (KNOWN_ISSUES.md, issue 12).
9. **Ids and corrections.** `ttc_id` is read from the end of `alert_id` and
   compared with the TTC's own id in the raw feed copies rideTO still has (60
   days of them); one that differs stops the build. A row filed as the wrong
   kind (a live incident as a planned closure, or planned subway work as a
   live alert) is found by its own words and listed in `corrections.csv`. The
   row stays as it was stored (KNOWN_ISSUES.md, issue 8).
10. **Outages.** `outages.csv` pairs the start and end rows of each elevator
    and escalator (KNOWN_ISSUES.md, issue 13).
11. **Files.** One gzipped JSON Lines file per Toronto day (by `observed_at`),
    month folders, four CSVs, and `manifest.json` with SHA-256 checksums.

## Reproducing it

```sh
node scripts/archive-public/fetch.mjs --out snapshot.jsonl \
     --captures-out captures.jsonl                                  # read-only SELECTs
node scripts/archive-public/build.mjs --input snapshot.jsonl \
     --captures captures.jsonl --out ./dataset --until 2026-12-21 \
     --gtfsrt-fields --open-feed-scope --end-not-recorded end-not-recorded.txt
```

The scripts are in rideTO's private repository and `fetch.mjs` needs read
access to its database, so this section is a record of how the files were
made; you cannot run it outside rideTO. What you can run is `verify.py`: it
works the summaries and the outages out again from the event rows and compares.
It follows the same written rules as the builder, so it finds a file that
breaks a rule, not a rule that is wrong. Every weekly release has to pass it
before it is published.
