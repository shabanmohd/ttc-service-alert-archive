# Known issues

Each issue says what is wrong, when, how many rows, and what this dataset
does about it. Issues 1 and 5 mention fields (`feed_updated_at`, `*_raw`,
`a1_corrected`, `content_hash`) that only the `full` build has; in the
`gtfsrt` build issue 1 touches no field at all. Counts are for this build
(open-feed scope, up to the end of 2026-12-27 Toronto time) unless they say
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
Alert durations in `alerts.*` are only as good as the last deactivation. From
1.4.1 `duration_flags` says so: `ended_in_feed_outage` marks an alert whose
last row is one of these.

## 4. A return with the same content is not recorded

When an alert left the feed and came back with identical text, poll-alerts
did not add a revision (it compares with the last archived revision). The
result is two `deactivated` rows in a row for the same alert: 1,369 such
pairs. The second deactivation means the alert was back in the feed in
between, from an unknown time.

## 5. Repeated identical revisions (folded in this dataset)

The source table repeats some revisions with no change. **This dataset folds
them** into the first row of each run and counts them in `repeats_folded`:
1,614 for the rows published here (473 in August, 1,063 in September, 39 in October, 30 in November, 9 in December). A repeat is counted on the first
row of its run, so a later version can raise the count on an earlier row: in
1.1.0 a repeat seen on 2026-12-01 raised revision 29558 (2026-11-27) from 0
to 1, and in 1.2.0 three repeats seen on 2026-12-02 and 2026-12-03 raised it
to 4.

`manifest.json` gives two totals. `stats.repeats_folded_published` (1,614)
is the sum of `repeats_folded` in these files.
`stats.repeats_folded_including_dropped` (2,570) also counts 956 repeats of
rows this build leaves out or turns into text-free events: 931 slow zone
rows, 12 service resumed notices and 13 elevator and escalator "back in
service" notices.
Before 1.1.1 the second total was called `stats.repeats_folded`.

## 6. One header is cut, and `description_text` is not the TTC's description

`description_text` is a copy of the header: rideTO's poller stored the
header there and never stored the TTC's own description. From 1.1.0 the
TTC's description, where it was recovered, is in `ttc_description`
(issue 12). `description_text` is the same as `header_text` in every row but one. In
revision 19978, a planned closure, the header was cut at 500 characters. Its
longer description came from a part of the website feed that GTFS-RT does not
carry, so it is left out.

## 7. Overnight stretches with no rows

The longest gaps between rows are 3 to 7 hours. Most fall overnight or early
in the morning (the longest: 2026-12-25, 3:46 a.m. to 10:20 a.m. Toronto
time, about 6.6 hours). Some are in daytime: 2026-09-07 (Labour Day) 9:31 a.m. to 1:22 p.m.,
2026-11-08 11:27 a.m. to 2:55 p.m., 2026-11-29 10:02 a.m. to 1:15 p.m. and
2026-12-26 (Boxing Day) 8:37 a.m. to 1:21 p.m. A row is written only when
something changes, so a quiet period and a polling outage look the same here.
The gaps of 2026-12-25 and 2026-12-26 were checked and were quiet: the job that
reads the feed ran every minute, and no TTC alert number is missing. In the
second, one escalator outage came back with the same words, so its start has no
row (issue 4). No day has zero rows.

## 8. Things in the feed that need care (not errors in the data)

- **Elevator notices name subway lines** (register A7): an elevator alert at
  a Line 1 station is not a Line 1 service alert. Use `alert_kind` or
  `effect`.
- **Line 1 directions** (register A9): "northbound" means toward Finch on the
  Yonge side and toward Vaughan on the University side.
- **Rows filed as the wrong kind**: 86 revisions (68 alerts) have an
  `alert_kind`, `effect` and `categories` that do not fit their text. The text
  is right, the parsed fields are not. `corrections.csv` lists each one with
  the values it should have; the rows themselves, and `alerts.*`, keep the
  values they were stored with. Use the reviewed values before you count by
  any of the three (issue 14 says how).
  - 78 are Line 5 and 6 incidents filed as planned closures, from 2026-08-14
    to 2026-09-26, the day rideTO fixed its parser. Their text ends with a
    sentence that names the company maintaining the line, and the parser read
    that as planned work (register A10).
  - 3 are delays put down to planned work, also filed as planned closures
    (504 King and 304 King on 2026-10-24, Line 1 on 2026-11-27). The TTC
    itself filed them as delays.
  - 5 are the other way round: planned subway work filed as live alerts. The
    TTC gave the work a name rideTO's parser did not know ("for tunnel
    improvements", "due to infrastructure upgrades").
- **A route that is not in the text**: revision 8077 (2026-09-05, 2:33 a.m.)
  says "504 King" and has `affected_routes` 304, the night service on King.
  That is not a mistake in the archive: the route comes from the TTC's own
  route field, and only when that is empty from the text.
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
  the TTC's own alert id (`ttc_id`), which can have a hyphen in it (issue
  14). Elevators and escalators have no TTC
  alert id. An elevator with a TTC elevator code gets an id built from that
  code and the station name, for example `ttc-elev-3S2L-stclairwest`: 201 of
  the 214 elevator ids. The other 13 elevators and every escalator get an id
  built from a hash of the header text (`ttc-elev-nonttc-...`). Either way
  the same id comes back when the same elevator, or the same text, comes
  back, so one id can hold many outages (issue 13).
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
Each release checks again, against rideTO's live table, every alert that would
otherwise be called `active`.

On 2026-12-06 rideTO's database added an end row for each of these alerts,
marked as inferred (column `inferred_from`): its time was placed from other
evidence, or is not known at all. rideTO did not observe those ends, so they
are left out of this dataset and these alerts stay `end_not_recorded`, with
no `ended_at`.
`manifest.json` counts them in `stats.inferred_ends_left_out` (36: the
32 alerts here and 4 service resumed notices, which this build leaves
out).

## 12. `ttc_description`: recovered from 2026-10-18 only

rideTO's poller never stored the `description` the TTC sends with each alert.
From 2026-10-18 00:20 Toronto time rideTO kept a raw copy of every distinct
feed item, and 1.1.0 takes the description from those copies.

- **Before 2026-10-18 the field is always empty.** Nothing was kept, so the
  TTC's descriptions from 2026-08-09 to 2026-10-17 are lost. An empty
  `ttc_description` there does not mean the TTC sent none.
- **Since then** (4,830 revision rows in this build), 142 rows have a
  description. On most rows the TTC sent none, or sent the header again, so
  the field is empty.
- **How a row is matched.** The raw copy must be the same alert (the
  `alert_id` rideTO stored it as, checked again by rebuilding the id from the
  raw item), have exactly the row's header, and have been in the feed while
  the row was the alert's latest version. All 8,505 usable copies passed the
  id check; none disagreed. Slow-zone copies (147) are not used: they are not
  in this build.
- **Left empty when not certain** (6 rows since 2026-10-18):
  - revision 20352 (a planned closure, 2026-10-21): the raw copy was first
    kept one poll after the row, so it cannot be proven to be the same item.
    Its copies had no description.
  - revisions 24753, 25786, 28189, 29807 and 30484: the TTC changed the
    description while the header stayed the same, so the row has two
    descriptions and the field cannot hold the right one.
- **Rows that began before 2026-10-18** stay empty even if the alert was still
  in the feed later. Two planned closures (revisions 18796 and 18798, first
  seen 2026-10-14) had a description from 2026-10-18 on; it is not attached.
- **Service resumed notices carry the old text.** When a "Regular service
  has resumed" notice has a description, it is nearly always the ended
  disruption's: 103 of the 104 raw copies of such notices with a description
  repeated the description the same TTC alert had during the disruption. It
  describes the disruption, not the resumption. Those notices are not in
  this build (README.md, "What is left out"), and a `back_in_service` row
  never has a description. rideTO's unpublished builds that keep the notices
  show that text as the TTC sent it.
- **It is the TTC's text, unchecked.** rideTO does not compare it with the
  header. It can describe a different part of the disruption (diverted
  routes, shuttle buses), and the TTC can edit it without changing the
  header (the five rows above).

## 13. One elevator id holds many outages: use `outages.csv`

An elevator's id is built from its elevator code and station (issue 9), so
every outage of that elevator has the same `alert_id`. In `alerts.*` that id
is one row: `first_observed_at` is the start of its first outage, `ended_at`
the end of its last, and `observed_minutes` the time between, including the
weeks the elevator worked.

- 201 of the 214 elevator ids are built this way. 156 of them hold two or
  more outages, and one holds 34.
- For elevators, the median `observed_minutes` is 1,421 hours (214 ended
  ids). The median outage is 2.7 hours, and 90% of outages end within 17.6
  hours. Some of the long ones are not certain: see "Feed outages" below.
- Escalator ids are built from the text, but the TTC often posts the same
  text again for a later outage, so 466 of the 1,348 escalator ids also hold
  more than one outage. It also works the other way round: when the TTC
  changes an escalator's text, often only the expected date, the same outage
  goes on under a new id.

**`outages.csv` sorts this out** (from 1.5.0). It has one row per outage of
one elevator or escalator, made from the revision rows:

- An outage runs from a `revision` row to the next end row
  (`back_in_service` or `deactivated`) that is not a feed outage
  (`mass_deactivation` false, issue 3). More `revision` rows before that end
  are changes to the same outage.
- Rows of the same machine (its type, station and code) are one outage when
  they overlap, or when one follows the other within 90 seconds. rideTO reads
  the feed every 60 seconds, so that is at most one reading without it.
- The code is the one in the `alert_id` when it has one, because the TTC's
  texts sometimes shorten it. Otherwise it is the one in the text.
- A few texts name no code, and neither does the id. Then the same station and
  the same place ("between concourse and Line 5 centre platform west side") is
  the same machine. It gets a code only when exactly one coded machine is at
  that place: 2 outages here (`outage_id` 5202 and 6822). A later release can
  learn such a code and correct the row. 18 outages have no code.

**One machine is its type, station and code together.** The codes of Lines 5
and 6 are short and repeat: 8 of them are both an elevator and an escalator of
the same station (Eglinton and Mount Dennis).

Counted this way, elevators have 887
outages with a start and an end, at 81 stations. 12 more ends have no
recorded start, and 0 outages were still open at the end of the snapshot.

**Outages with no start.** An end row that follows another end row, with no
`revision` between them, is an outage whose start was not recorded. The
elevator or escalator came back into the feed with the same text, which adds
no row (issue 4), or the outage began before 2026-08-09 (issue 2). They have
no `duration_minutes`. They are common for escalators: of 2,626 escalator
outages with an end, 837 have an unknown start.

**Feed outages.** When the TTC's feed failed during an outage, nobody can say
whether the machine came back in the meantime. The outage is kept as one row
and marked `feed_outage_during`. Work your answer out with and without them:
leaving them out also leaves out more of the long ones. 849 of the 887 elevator
outages with a start and an end have no such mark. For those the median is
2.7 hours, and 90% end within 14.5 hours.

**What it cannot show.** `duration_minutes` is how long the alert was in the
TTC's feed, as rideTO saw it. It is not a repair time. An elevator that was out
with no alert is not here, and an alert left up after a repair makes an outage
look longer.

Up to 1.4.1 this issue told you to count by `alert_id`. For the days to
2026-12-20 that gave 871 elevator outages with a start and an end where there
are 853, and 86 ends with no start where there are 11: most of the 86 were one
ending seen twice, first as the alert leaving the feed and a minute later as
the "back in service" notice.

## 14. One TTC alert can be several rows: how to count

A row in `alerts.*` is one `alert_id`, and that id is built partly from the
alert's first words. So one TTC alert can have several rows:

- **It was reworded.** "No service between Woodbine and Victoria Park" becomes
  "Trains are not stopping at Victoria Park" under the same TTC number, and
  gets a second row.
- **It covers several branches.** The TTC sends one item per branch and numbers
  them `77646`, `77646-1`, `77646-2`.

This build has 6,022 service alert and planned closure rows for 5,424 TTC
alert numbers. Counting rows makes a route with long, often reworded
disruptions look worse than it was.

**How to count.** Take the part of `ttc_id` before the hyphen and count each
number once. For one route, count each number once among the rows whose
`affected_routes` hold that route. Do not count whole `ttc_id` values per
route: an alert can start as `74342-1` and go on as `74342` on the same branch.

- **Elevators and escalators have no `ttc_id`.** Their outages are in
  `outages.csv` (issue 13).
- **To count by kind, use `revisions.csv` with `corrections.csv`.** A row filed
  as the wrong kind (issue 8) is wrong in `alerts.*` too. Match on
  `revision_id`, take the reviewed values where there are any, then count each
  TTC number once.
- **`effect` is wider and narrower than its name.** `NO_SERVICE` includes
  trains passing one station without stopping. A stretch with no trains where
  shuttle buses run is often filed `SHUTTLE`. To count unplanned stoppages,
  look for "No service" in the `header_text` of the rows whose kind is `alert`
  after the step above. README.md has the code.
- **What that gives.** In this build 159 alerts on Line 1, 231 on Line 2, 10 on
  Line 4, 98 on Line 5 and 73 on Line 6. Without the corrections it would be 84
  on Line 5 and 55 on Line 6, and the same on the others. Up to 1.5.0 this
  issue left the corrections out. If you counted Line 5 or 6 that way, please
  run it again.
- **Count planned closures apart.** They are worded in other ways ("There will
  be no subway service", "will be closed"), and the TTC posts most of them
  elsewhere (issue 8).

## 15. `ttc_id` was cut short on some alerts before 1.4.1

Up to 1.4.0, an id with a hyphen lost everything before it: `77646-1` was
published as `1`. That hit 46 alerts and 96 revision rows, in 42 daily files,
from 2026-08-12 to 2026-12-20. Grouping by `ttc_id` put unrelated disruptions
together. 1.4.1 publishes the whole id and changes nothing else in those rows.
`alert_id` was always right. Every build now compares `ttc_id` with the TTC's
own id in the raw feed copies rideTO still has (60 days of them).
