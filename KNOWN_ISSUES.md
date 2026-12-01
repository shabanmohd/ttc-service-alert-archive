# Known issues

Each issue says what is wrong, when, how many rows, and what this dataset
does about it. Issues 1 and 5 mention fields (`feed_updated_at`, `*_raw`,
`a1_corrected`, `content_hash`) that only the `full` build has; in the
`gtfsrt` build issue 1 touches no field at all. Counts are for this build
(open-feed scope, up to the end of 2026-11-30 Toronto time) unless they say
otherwise. Register references (A1, A3 and so on) point to rideTO's data
quality register.

## 1. TTC times are Toronto local time wearing a fake `Z` (register A1)

The TTC feed writes every time (`lastUpdated`, closure start and end) as
Toronto wall-clock time with a `Z` suffix, which claims UTC. Read as UTC,
everything is 4 hours off in summer and 5 in winter.

- From 2026-08-11 01:06 UTC onward, rideTO stored real instants. Checked
  against the raw feed captures kept since 2026-10-18: for 4,754 of 5,900
  captured items the stored time matches the feed string to the second; the
  rest are `lastUpdated` changes with no content change, which the archive
  does not record (issue 4). No offset error was found.
- **Before that** (revision ids 1 to 1012, 2026-08-09 16:32 UTC to
  2026-08-11 01:01 UTC), two fields were stored wrong: `feed_updated_at` one
  hour late (converted as if Toronto were always UTC-5), and the closure
  window `active_period_start`/`active_period_end` four hours early (stored
  as if the wall clock were UTC). In the source table 785 revisions are affected,
  36 of them with a closure window. The `full` build corrects them and marks them
  `a1_corrected: true`. The correction was checked on the one alert seen on
  both sides of the fix (`ttc-scheduled-...-73603`, revisions 1002 and 1013):
  the corrected old row matches the new one exactly.
- The `*_raw` fields hold the TTC's string rebuilt from the real instant
  (Toronto wall clock plus `Z`, three decimals). The feed itself sometimes
  sends fewer decimals (`09.67Z`), so compare by value, not by text.
- If the feed sent no `lastUpdated`, rideTO used the time of the poll. This
  cannot be told apart in the data; before the fix such rows were also
  shifted one hour by the correction.

## 2. History before 2026-08-09 does not exist (register A3)

The feed has no history, and rideTO's archive started on 2026-08-09. Alerts
already in the feed then appear only from their first change or their end.
7 alerts have a deactivation as their first row; their summary row says
`start_unknown: true`. Other alerts that were already running on 2026-08-09
cannot be identified, so their `first_observed_at` may be later than their
real start.

## 3. Feed outages ended every alert at once (2026-08-10 to 2026-09-24)

A timed-out or empty fetch used to deactivate every active alert, and the
next good poll brought them back. 27 polls ended 20 or more alerts at once,
662 rows in this dataset, the last on 2026-09-24 17:41 Toronto time; rideTO fixed it
that night. Those rows are kept and marked `mass_deactivation: true`; the
alert's next row is usually its return. **Do not count them as real ends.**
Alert durations in `alerts.*` are only as good as the last deactivation:
check `mass_deactivation_count`.

## 4. A return with the same content is not recorded

When an alert left the feed and came back with identical text, poll-alerts
did not add a revision (it compares with the last archived revision). The
result is two `deactivated` rows in a row for the same alert: 1,195 such
pairs. The second deactivation means the alert was back in the feed in
between, from an unknown time.

## 5. Repeated identical revisions (folded in this dataset)

The source table repeats some revisions with no change. **This dataset folds
them** into the first row of each run and counts them in `repeats_folded`:
1,601 for the rows published here (473 in August, 1,063 in September, 39 in
October, 26 in November).

## 6. One header is cut

`description_text` is the same as `header_text` in every row but one. In
revision 19978, a planned closure, the header was cut at 500 characters. Its
longer description came from a part of the website feed that GTFS-RT does not
carry, so it is left out.

## 7. Overnight stretches with no rows

The longest gaps between rows are 3 to 5 hours. Most fall overnight or early
in the morning (the longest: 2026-08-24, 12:53 a.m. to 5:53 a.m. Toronto
time). Some are in daytime: 2026-09-07 (Labour Day) 9:31 a.m. to 1:22 p.m.,
2026-11-08 11:27 a.m. to 2:55 p.m. and 2026-11-29 10:02 a.m. to 1:15 p.m. A
row is written only when something changes, so a quiet period and a polling
outage look the same here. No day has zero rows.

## 8. Things in the feed that need care (not errors in the data)

- **Elevator notices name subway lines** (register A7): an elevator alert at
  a Line 1 station is not a Line 1 service alert. Use `alert_kind` or
  `effect`.
- **Line 1 directions** (register A9): "northbound" means toward Finch on the
  Yonge side and toward Vaughan on the University side.
- **Line 5 and 6 text** (register A10) ends with an ownership sentence that
  mentions maintenance. Before 2026-09-26, rideTO's parser read that as
  planned work: 78 revisions (60 alerts) of live Line 5 and 6 incidents have
  `alert_kind` `scheduled` and `effect` `SCHEDULED_CLOSURE`. The text is
  right, the two parsed fields are not. Leave them out when you count planned
  closures.
- **Planned closures are mostly elsewhere** (register A8): the TTC posts
  most planned work on its service advisories page, not in this feed, so
  this archive under-counts planned closures.
- **Parsed fields are rideTO's** (`effect`, `categories`, `affected_routes`,
  `alert_kind`) and reflect the parser version at the time of each row. They
  were not re-parsed for this dataset.

## 9. Identity

- `revision_id` is unique and never reused. 7 ids between 1 and the maximum
  were never assigned (normal for a database sequence). The table is
  append-only by design: rows are never edited or deleted.
- `alert_id` is rideTO's id. For `alert` and `scheduled` kinds it ends in
  the TTC's own alert id (`ttc_id`). Elevators and escalators get an id rideTO builds from the content.
- The source table also holds 2 rows of a rideTO test alert
  (`test-realtime-validation-20260812`, 2026-08-12). They are not TTC data
  and are left out of this dataset.

## 10. The scope was checked on one day

Which kinds of alert are in the TTC's open data feed was checked for about
ten hours on 2026-12-01 (README.md, "What is left out, and why"). The earlier
months could not be checked: neither feed keeps history.

## 11. 32 alerts with no recorded end

For 32 alerts the last row is a revision, although the alert had left the feed
before the snapshot (rideTO's live table no longer held it). Their
`status_at_snapshot` is `end_not_recorded` and they have no end time. The same
gap may exist inside the history of other alerts, where it cannot be seen.
