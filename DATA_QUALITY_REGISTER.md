# TTC and Toronto open-data quality register

This register lists every data defect rideTO has found in the feeds and
datasets it uses, with the evidence for each one. Commit ids and file names
refer to rideTO's private code and are available on request. rideTO is an independent,
self-funded, non-commercial transit app for TTC, GO and UP riders.

The idea comes from the quality-issues register in the UK Government Data
Quality Framework. The goal is not perfect data. The goal is to know where each
source is reliable enough for its purpose, and to make our workarounds easy to
repeat for anyone else who builds on the same data.

**Last check: 2026-12-02.** That day every entry marked still present, fixed
upstream or new on 2026-11-26 was re-checked against the live TTC alert feed,
gtfsrt.ttc.ca, both TTC GTFS packages on open.toronto.ca (downloaded again),
the catalogue (CKAN API), the rideTO database and the current code. For the
worked-around entries we confirmed that the workaround code is still in place,
and re-measured some of them. Each entry gives its own check date.

**Last full check: 2026-11-26.** Every entry was re-checked that day.

**Fact-check: 2026-12-03.** Every entry was tested again against the live
sources, the current files and the rideTO database. Two were corrected (A2's
date, A10's "every"), and the sources of a few lines were made clearer.

**Status words.**
- **Still present:** the defect is still in the source, and rideTO does not
  fully handle it (or there is nothing to handle).
- **Worked around:** the defect is still in the source, and rideTO handles it.
- **Fixed upstream:** the source no longer has the defect.
- **Withdrawn:** our report was wrong. Kept so nobody re-reports it.

**Maintenance rule.** An entry needs evidence: a pinned test fixture, a commit,
a query, or a dated observation. Add entries as they are found. Never delete an
entry that was fixed upstream. Mark it fixed with a date, because "broken from X
to Y" is what a later user of historical data needs to know.

**Sharing.** Written so it can be shared with opendata@toronto.ca and the
civic-tech community as it is. Nothing here is a complaint. Several entries
exist only because the TTC publishes enough data for the defect to be found.

Dimensions use the UK DQF words: completeness, timeliness, consistency,
validity, uniqueness, accuracy.

## Summary

| # | Dataset | Problem | Impact if not handled | Status (2026-12-02) |
|---|---|---|---|---|
| A1 | TTC alerts JSON (alerts.ttc.ca) | Toronto local times sent with a UTC "Z" suffix | Closures shown 4 to 5 hours early | Worked around |
| A2 | TTC alerts JSON | Multi-night closures had a window for night one only | Later nights missed | Fixed upstream (every capture since 2026-10-22) |
| A3 | TTC alerts JSON | No history: edits overwrite, cleared alerts vanish | No record of past disruptions | Worked around |
| A4 | TTC alerts JSON, slow-zone page | "(x2)" suffix inside station names | Odd names, failed name matching | Worked around |
| A5 | TTC alerts JSON | Same alert id seen with different header formats | Header text is not a stable key | Worked around |
| A6 | TTC alerts JSON | Description field repeats the header | None | Withdrawn (2026-12-02) |
| A7 | TTC alerts JSON | Elevator notices name subway lines | Line wrongly flagged as disrupted | Worked around |
| A8 | TTC alerts JSON, maintenance page | Planned closures split across two sources | Planned closures missed | Worked around |
| A9 | TTC alerts JSON | Line 1 direction words flip at Union | Wrong direction shown | Worked around |
| A10 | TTC alerts JSON | Line 5 and 6 ownership text contains "maintenance" | Live delays labelled planned closures | Worked around |
| A11 | TTC alerts JSON | "No end time" sent as year 0001 | Alerts look ended in year one | Worked around |
| B1 | TTC maintenance page | No stable advisory id | None | Withdrawn (2026-12-02) |
| B2 | TTC maintenance page | First clock time in a title means different things per type | Late openings read backwards | Worked around |
| B3 | TTC maintenance page | Live page only, no history, times only in the text | No record of past advisories | Still present |
| B4 | TTC maintenance page | Cancelled and single-track advisories look like closures | Closure shown when trains run | Worked around |
| C1 | NextBus (Umo IQ) | Route variants differ from GTFS | Missing or wrong predictions | Worked around |
| C2 | NextBus | Stops have two ids | Predictions at wrong stop | Worked around |
| C3 | NextBus | Liveness is guessed, never stated | Estimates shown as live | Worked around |
| C4 | TTC surfaces | Route and line names differ by surface | Alerts not matched to saved routes | Worked around |
| C5 | NextBus | Retired since 2025-11-30 but still running | Arrivals could stop without notice | Worked around |
| C6 | TTC GTFS-RT (gtfsrt.ttc.ca) | Trip updates mix stop codes and BusTime ids | Arrivals shown at the wrong stop | Worked around |
| D1 | Delay datasets | Gaps and undocumented delay codes | None in rideTO (not used) | Still present (codes) |
| D2 | open.toronto.ca pages | "Retired" label seen without JavaScript | None | Withdrawn |
| E1 | TTC GTFS static | Express and local poles at one place are separate stops | One stop shown as two | Worked around |
| E2 | TTC GTFS static | Holiday service only in calendar_dates | Sunday times shown on holidays | Worked around |
| E3 | TTC Routes and Schedules (portal) | Resource was an empty 22-byte zip | Timetables would have expired | Fixed upstream (2026-11-05) |
| E4 | Merged GTFS - TTC Routes and Schedules | School and extra trips folded into weekday service | School trips shown on non-school days | Still present |
| F1 | TTC GTFS-Realtime catalogue entry | Entry describes alerts only | Developers miss live subway arrival data | Still present |

Counts: 19 worked around, 4 still present, 2 fixed upstream, 3 withdrawn
(28 entries, 25 of them real problems; 4 of those, A7, A9, A10 and B2, are
correct data that is easy to misread rather than defects). On 2026-12-02 A6 and B1 moved from
still present to withdrawn: both described rideTO's own derived data, not the
TTC source (see each entry).

---

## A. TTC live alerts feed (`alerts.ttc.ca` JSON, read by `poll-alerts`)

### A1. Every timestamp is Toronto local time with a fake `Z` (UTC) suffix
**Dimension:** accuracy · **Status: Worked around** (checked 2026-12-02)

`lastUpdated`, `activePeriod` and the closure `startTime`/`endTime` values are
all Toronto wall-clock times that end in `Z`. Read as the UTC they claim to be,
everything shifts by 4 or 5 hours, depending on daylight saving time. Before our
fix, every nightly closure showed as "in effect" from about 7:59 p.m., hours
early, so the status board said "Shuttle buses running" while trains ran. A
first fix that hard-coded `-05:00` was itself wrong from March to November.

*Still present:* fetched at 15:51 UTC on 2026-12-02, the feed's `lastUpdated`
was `2026-12-02T10:50:03.59Z`, which is Toronto time. Alert 81591 (St George
security incident) started at `2026-12-02T10:49:05Z` in the JSON, while the
TTC's GTFS-RT alert feed (gtfsrt.ttc.ca) gave the same alert the correct epoch
time, 15:49:05 UTC. All 4,721 route and accessibility items captured from
2026-11-02 to 12-02 have a `lastUpdated` ending in `Z`. (On 2026-11-26 an item
first seen at 03:46 UTC carried `2026-11-26T22:45:08.55Z`.)

*Workaround:* a DST-aware `torontoLocalToUtc()` (`160406dc`, 2026-08-10), now
shared in `supabase/functions/_shared/toronto-time.ts`. Tests pin a real
production alert. A daily health check alarms if stored windows drift from the
alert text. Any new reader of these timestamps must use the converter, never
`new Date(raw)`.

### A2. Multi-night closures carried a window for night one only
**Dimension:** completeness · **Status: Fixed upstream** (every capture since 2026-10-22; checked 2026-12-02)

A "nightly, Monday to Thursday" closure used to carry a machine-readable
window for the first night only. The full timetable was only in the prose.

*Now:* the feed sends one window per remaining night, in `childAlerts`. On
2026-12-02 the Line 1 Bloor-Yonge to Osgoode closure (alert 81224, "nightly
Monday, November 30 to Thursday, December 3") carried windows for the two
nights left, Dec 2 and Dec 3. On 2026-11-30 the same alert carried all four.
On 2026-11-25 the Nov 23 to 26 closure carried windows for Nov 24, 25 and 26,
and a past night's end was the real reopening time.

Across 74 captures of 18 "nightly" alerts from 2026-10-18 to 12-02, 58 carry
two or more windows. Only 5 captures lacked a night that was still ahead, all
on 2026-10-20 and 10-21: alert 78173, which the TTC replaced with 78622 that
day, and alert 78619. Every capture first read since 2026-10-22 lists every
remaining night. Our capture table starts on 2026-10-18, so the exact change
date is not known.

*rideTO still reads the prose* (`parseClosureSchedule`,
`isFutureScheduledAlert`), which costs nothing and covers a regression.

### A3. Alert history cannot be seen in the feed
**Dimension:** completeness (of history) · **Status: Worked around** (checked 2026-12-02)

Edits overwrite an alert in place under the same id. Cleared alerts simply
disappear. There is no history endpoint, so "when did this start, how did it
change, when was it cleared" cannot be rebuilt from the source.

*Workaround:* the `alert_revisions` append-only archive (`c0169899`,
2026-08-09) stores one row per content change and one per deactivation. On
2026-12-02 it held 30,895 rows from 2026-08-09 onward. Everything before
2026-08-09 is lost.

### A4. A de-duplication suffix leaks into station names
**Dimension:** validity · **Status: Worked around** (checked 2026-12-02)

Reduced-speed-zone text arrives with `(x2)`-style suffixes on station names
("Rosedale (x2)").

*Still present:* 0 alert headers since 2026-10-09 carry it, but the TTC slow-zone
page did on 2026-11-26 and again on 2026-12-02 ("Westbound Greenwood to
Donlands (x2)"). The same day the alert feed carried that zone as two
separate alerts (81062 and 81144).

*Workaround:* `DUPLICATE_SUFFIX` in `src/lib/data/station-resolver.ts` strips it.

### A5. The same alert id appears with different header formats
**Dimension:** consistency · **Status: Worked around** (evidence from 2026-08-10, not re-measured since; code confirmed 2026-12-02)

The same alert id was captured with different header formats in `alert_cache`
and `alert_revisions` on the same day (2026-08-10). Header text must be treated
as changing per revision, never as a stable key. rideTO keys on the alert id
and a content hash (`content_hash` in `poll-alerts`). Not re-measured on
2026-11-26 or 2026-12-02.

### A6. `description_text` repeats `header_text` (withdrawn 2026-12-02)
**Dimension:** completeness (empty field) · **Status: Withdrawn** (2026-12-02)

*What we reported:* on 2026-08-10 all 909 archived revisions had identical
header and description, and on 2026-11-26 only 2 of 14,818 revisions with a
description differed.

*Why it is withdrawn:* those counts came from rideTO's own table, and
`poll-alerts` itself copies the header into `description_text` for route
alerts (`supabase/functions/poll-alerts/poll.ts`, since January 2026). The
TTC's own `description` field does not repeat the header. Of 6,986 route and
accessibility items captured from 2026-10-18 to 12-02, 6,787 (97%) have an
empty `description`, and the 199 that have one (89 alert ids) never repeat
the header: they add other text, such as when service ends each night. On
2026-12-02 all 34 live items had an empty `description`. In the TTC's GTFS-RT
alert feed the same day, none of the 15 alerts with a description repeated
its header. An empty optional field is not a defect. **Not a defect in the
TTC's data: the repeat was our own copy.**

### A7. Elevator and escalator notices name subway lines
**Dimension:** validity (trap for readers) · **Status: Worked around** (checked 2026-12-02)

Notices such as "Bay: Escalator 2D3E out of service from Line 2 platform" name a
line. A simple "mentions Line N, so Line N is disrupted" rule misreads them.

*Still present:* 1,009 of 1,764 elevator or escalator revisions from 2026-10-09
to 12-02 name a subway line (57%; 927 of 1,589 on 2026-11-26). On 2026-12-02,
for example: "Broadview: Elevator 6D2L out of service between concourse and
Line 2 eastbound platform".

*Workaround:* the disruption parser's negative test set pins these notices as
not-a-disruption.

### A8. Planned closures are split between the feed and the maintenance page
**Dimension:** completeness (two channels) · **Status: Worked around** (checked 2026-12-02)

The August 2026 corpus held only 4 advance notices of planned subway closures
in the feed. The planned-work register lives on the TTC maintenance web page
(section B), in a different format.

*Now:* the feed carries more advance notices ("There will be no subway
service..."): 4 alert ids in August, 8 in September, 15 in October and 11 in
November, plus 13 to 33 a month of in-effect notices ("There is no subway
service... due to planned track work"). The maintenance page still lists work
further ahead: on 2026-12-02 it listed 4 advisories, up to Dec 7 to 11, while
the feed carried one advance notice (Dec 2 and 3 nights). We have not checked
whether every planned closure now appears in both.

*Workaround:* `scrape-maintenance` reads the page, and `parsePlannedMaintenance`
is now used by the status board and stop sheets
(`1937ef382`, 2026-10-10; `2b2d63c31`, 2026-10-25). The 2026-09-26 note that
it had no caller is out of date.

### A9. Line 1 direction words depend on the branch
**Dimension:** consistency (of meaning, not a feed error) · **Status: Worked around** (checked 2026-11-26; code confirmed 2026-12-02)

"Northbound" means toward Finch on the Yonge branch and toward Vaughan on the
University branch. At Union every departure is northbound. The TTC uses the
words correctly (checked against all 122 corpus alerts in August), but a reader
that treats directions as compass points will get Line 1 wrong.

*Workaround:* `directionContradictsSegment` (`d04b9128`) in
`src/lib/disruption/parser.ts`.

### A10. Line 5 and 6 alerts end with ownership text that reads as planned work
**Dimension:** validity (keyword pollution) · **Status: Worked around** (checked 2026-12-02)

Many Line 5 and 6 alerts (78 of 169 revisions from 2026-10-09 to 12-02) end with
"Line N is owned by Metrolinx, maintained by
... Maintenance and proudly operated by the TTC." A reader that looks for
planned-work words ("maintenance") files every live Line 5 or 6 incident as a
planned closure. Before the fix, rideTO showed 79 revisions in 48 days with a
"Scheduled Closure" badge.

*Still present:* 78 revisions from 2026-10-09 to 12-02 carry the text (70 on
2026-11-26).

*Workaround:* `classificationText()` in `poll-alerts/classify.ts` removes the
clause before keyword matching (2026-09-26).

### A11. "No end time" arrives as the year 0001 (new 2026-11-26)
**Dimension:** validity · **Status: Worked around** (checked 2026-12-02)

When an alert has no end, `activePeriod.end` is `0001-01-01T00:00:00Z`, which is
.NET's `DateTime.MinValue`. Stored as it is, every such delay would claim to
have ended in year one.

*Evidence:* 19 of 22 live alerts on 2026-09-30. 25 of 34 live items on
2026-12-02. 2,280 of 4,721 route and accessibility items captured from
2026-11-02 to 12-02 (48%; 2,216 of 4,804 from 2026-10-28 to 11-26).

*Workaround:* `isUnsetTime()` in `supabase/functions/poll-alerts/active-period.ts`
treats it as "no end given" (`22b86294b`, 2026-09-30).

## B. TTC planned-maintenance page (read by `scrape-maintenance`)

### B1. No stable advisory id (withdrawn 2026-12-02)
**Dimension:** uniqueness · **Status: Withdrawn** (2026-12-02)

*What we reported:* the advisory id changes between reads, so a re-read can
mint a new id for the same advisory. On 2026-08-10 rideTO's table held 6 rows
for 4 advisories, and on 2026-11-26 rows 204 and 209 were read as the same
Line 2 closure on 2026-11-21 under two ids.

*Why it is withdrawn:* the id in that table is rideTO's own (a hash of the
advisory URL, `generateMaintenanceId`), not a TTC field. The TTC's listing,
which `scrape-maintenance` reads, gives every advisory a stable id (an `Id`
GUID) beside its URL. All 23 advisories captured from 2026-10-18 to 12-02 kept
one GUID and one URL for as long as they were listed, and the 4 listed on
2026-12-02 carry the same GUIDs as when first seen. Rows 204 and 209 have since
been removed by routine cleanup; the capture table shows two different
advisories for that day, Kipling to Keele (listed 2026-11-05 to 11-09) and St
George to Broadview (listed 2026-11-10 to 11-22), each with its own GUID. The
cause of the August duplicates was not traced. rideTO could key on the GUID.
**Not a defect in the TTC's data: the changing id was our own.**

### B2. The first clock time in a title means different things per advisory type
**Dimension:** consistency (trap for readers) · **Status: Worked around** (checked 2026-12-02)

The listing has no time fields (see B3), so times come from the title. For a
closure the first time is the start ("Early closure starting at 11:59 p.m.").
For a late opening it is the time service opens ("Late opening at 12 p.m. on
Sunday, November 1", Line 2 Jane to Ossington). A reader that takes the first
time as the start reads a late opening backwards. rideTO's own `start_time`
column did this before the fix. (Reworded 2026-12-02: the earlier text named
that rideTO column as if it were a TTC field.)

*Workaround:* the parser reads each time's role from its cue word (`f8ce99d90`,
2026-10-12; `3a55c2c0d`, 2026-10-13), and `PlannedWindow.startMin` is 0 for a
late opening. No late opening was listed on 2026-11-26 or 2026-12-02. The last
one captured was Line 2 Jane to Ossington, listed 2026-10-22 to 11-01.

### B3. The page is a live mirror with no history, and times are only in the text
**Dimension:** completeness · **Status: Still present** (checked 2026-12-02)

Advisories are removed when work finishes. There is no archive. On 2026-12-02
the listing held 4 advisories; the Line 2 Warden to Kennedy weekend closure of
Nov 28 and 29 had already gone.

Each listing result carries an id, a URL, a site path and an HTML snippet.
Multi-day advisories carry start and end dates inside that HTML snippet. The 7
single-day advisories captured since 2026-10-18 carry one plain date instead
(25 captures of 23 advisories since 2026-10-18). No advisory has a time field: clock
times are only in the title, so every window has to be parsed from the prose
(see B2). rideTO keeps its own copies in `alert_capture` (sources `maint-page`
and `maint-search`, from 2026-10-18).

(Reworded 2026-12-02: the earlier text counted missing start and end times in
rideTO's own table, which are parse results, not TTC fields.)

### B4. Cancelled and single-track advisories look like closures
**Dimension:** validity · **Status: Worked around** (checked 2026-11-26; code confirmed 2026-12-02)

"CANCELLED" advisories stayed listed like live closures, and "Planned
single-track operation" read as a closure. On 2026-09-26 a cancelled Kipling to
Jane closure showed as live for about 6 hours.

*Workaround:* `scrape-maintenance` stores cancelled advisories as inactive
(`ef53eaa49`, 2026-09-27). Single-track nights are "limited service", not a
closure (parser, 2026-10-10).

## C. Real-time arrivals: NextBus (Umo IQ) and TTC GTFS-RT

### C1. NextBus route variants differ from GTFS static
**Dimension:** consistency · **Status: Worked around** (checked 2026-11-26; code confirmed 2026-12-02)

Short-turn `S` branch tags, `A/B/C/D` letter variants, 31 variants that never
return predictions, and different direction labels. Details are in
rideTO's internal audit of 2026-10-08. Since 2026-10-08 rideTO
reads BusTime first, and NextBus is only a fallback.

### C2. NextBus stops have two ids
**Dimension:** uniqueness · **Status: Worked around** (checked 2026-11-26; code confirmed 2026-12-02)

The same stop has different ids depending on the API call (routeConfig or
predictions). See the audit's "Stop ID Dual Identity" section. NextBus is a
fallback only. BusTime has its own version of this problem (C6).

### C3. NextBus liveness is guessed, never stated
**Dimension:** validity · **Status: Worked around** (checked 2026-12-02)

No field says "this prediction comes from GPS". The only signal is that a
prediction has `epochTime`, and every prediction has it. On 2026-09-26, 35 of 67
sampled predictions were `affectedByLayover="true"` estimates for a bus still
at its terminal. On 2026-11-26 the share was 37 of 55 (67%). On 2026-12-02 the
daily health check (11:21 UTC, 4 busy stops) counted 45 of 61 (74%).

*Workaround:* BusTime is the primary source since 2026-10-08 (get-eta v48) and
gives a real per-trip timestamp. Layover estimates show as plain minutes with
no live icon (`7ab3339c8`, 2026-10-09).

### C4. Route and line names differ across TTC surfaces
**Dimension:** consistency · **Status: Worked around** (checked 2026-12-02)

The alerts feed says "504 King" where riders and other surfaces say "504".
Exact text matching silently dropped every such notification until
`expandQueryRoutes`/`targetsMatch` (2026-08-06) made matching tolerant. Of
3,467 route-alert revisions in November 2026, 1,732 start with a route number and name.

Line names also differ. Line 1 is "Line 1 Yonge-University" in alerts and
"Line 1 (Yonge-University)" in the TTC Routes and Schedules package and on the
maintenance page, which has also shown "yonge-university line" (2026-11-17)
and "Line 1 (Yonge-University" with no closing bracket (2026-11-05). The
Merged GTFS package says "Yonge-University Line". (Corrected 2026-12-02: the
"Line 1 (Yonge - University)" given before for the maintenance page is
rideTO's own normalized name.)

### C5. NextBus is retired but still running
**Dimension:** timeliness · **Status: Worked around** (checked 2026-12-02)

The catalogue entry `ttc-real-time-next-vehicle-arrival-nvas` is marked retired
(`is_retired: true` on 2026-11-26 and 2026-12-02), with a decommission notice
for 2025-11-30 that points to the BusTime entry. The feed still answered for
all 4 probe stops on 2026-11-26, and again in the daily health check on
2026-12-02. A quiet failure (a valid empty reply) would turn every surface
time into timetable times.

*Workaround:* rideTO switched to TTC BusTime GTFS-RT on 2026-10-08 (get-eta
v48), reading `gtfsrt.ttc.ca` then `bustime.ttc.ca`, with NextBus as the last
fallback. An ETA study against observed arrivals
(`docs/eta-study-2026-10-07/REPORT.md`) found BusTime more accurate in both
peaks. The daily health check watches all three hosts.

### C6. GTFS-RT trip updates mix stop codes and BusTime ids (new 2026-11-26)
**Dimension:** consistency, uniqueness · **Status: Worked around** (checked 2026-12-02)

`gtfsrt.ttc.ca/trips/update` serves the same trips and times as
`bustime.ttc.ca`, but rewrites stop ids to public stop codes, and leaves some
as BusTime ids. Many BusTime ids are also the public code of a different stop,
so an id alone cannot say which stop is meant, and arrivals can land on the
wrong stop. BusTime stop ids differ from stop codes (King and Spadina
westbound: BusTime 11186, stop code 15647), and trip ids change with every
surface GTFS release.

*Evidence:* `docs/eta-study-2026-10-07/REPORT.md` (about 0.7% left as BusTime
ids on 2026-10-07). Before the fix, foreign "Live" rows appeared at 9 stops.
On 2026-12-02 (15:52 UTC), `/trips/update` held 27,833 stop times on 1,876
trips. Read against the current BusTime GTFS (S1000544): 16,221 (58%) carried
an id that is both a stop code and another stop's BusTime id, which only the
trip's route resolves; 210 (0.8%) stayed ambiguous even with the route; 34
(0.1%) carried an id that exists only as a BusTime id; and 51 (0.2%), all on
route 600, which no TTC GTFS package lists, matched no stop at all.

*Workaround:* a daily stop map with an `otherCodes` list and per-stop route
sets (`stopRoutes`), so an arrival filed under a stop its route does not serve
is dropped (`c1cc8fda6`, `613f123c1`, 2026-10-07). In the current map
(S1000544) the `otherCodes` list is empty, so the route sets do the work.

## D. open.toronto.ca historical delay datasets

### D1. Gaps and undocumented codes in the delay data
**Dimension:** completeness, validity · **Status: Still present (codes)** (checked 2026-12-02)

Steve Munro's June 2026 reviews ([subway, June 3](https://stevemunro.ca/2026/06/03/reviewing-subway-delay-data-2025-2026/); [surface, June 27](https://stevemunro.ca/2026/06/27/reviewing-ttc-surface-delay-data-2025-2026/)) found missing months (no May 2026 bus data),
undocumented delay codes, about 20% of bus delays logged as "Other", and no
derailment code.

*Now:* on 2026-12-02 the "since 2025" CSV files (last refreshed 2026-11-23)
were downloaded again and recounted. They have every month from January 2025
to October 2026 for bus, subway and streetcar. May 2026 bus data is present
(4,893 rows). Codes not in the dataset's own "Code Descriptions" file (last
changed 2025-04-07): bus 35 codes on 8,200 of 112,771 rows (7%), subway 11
codes on 2,234 of 50,682 rows (4%), streetcar 75 codes on 3,986 of 25,882 rows
(15%; many are bus codes such as `EFO`). Bus rows with a code described only
as "OTHER" (`EFO`, `MFO`, `PFO`, `SFO`): 23,142 of 112,771 (21%). No Code
Descriptions file has a derailment code. rideTO does not build on this data.

### D2. Dataset pages say "Retired" while the data still updates (withdrawn)
**Dimension:** accuracy (metadata) · **Status: Withdrawn** (2026-09-25; still true 2026-12-02)

The 2026-08-09 check read the pages without running JavaScript. Every dataset
page ships a hidden "Retired" label that the page script shows only when
`is_retired` is true. The CKAN API is the source of truth. On 2026-11-26 and
again on 2026-12-02 the subway, bus and streetcar delay datasets were all
`is_retired: false`, last refreshed 2026-11-23. **Not a defect in the
portal's data.** For scripted checks of the portal, query the CKAN API, never the
rendered page.

## E. TTC GTFS static (weekly download, `transform-gtfs.js`)

### E1. Express and local poles at one place are separate stops with no link
**Dimension:** uniqueness · **Status: Worked around** (checked 2026-11-26; code confirmed 2026-12-02)

A 900-series express route often boards at its own `stop_id` a few metres from
the local stop. In the old package nothing links the two, so an app shows two
"stops" where riders see one, each with only part of the routes.

*Partly fixed upstream:* the Merged GTFS package (from 2026-11-01) has
`parent_station` for station stops and names the bus bay (14624 "Don Mills
Station at Bus Bay 3", 14625 "Bus Bay 4", both under 13682). 18 of rideTO's 26
sibling pairs now share a parent station. The other 8 pairs (street stops and bus
terminals, for example 15885/15886 at Centennial College) still have no link.

*Workaround:* `scripts/add-express-siblings.js` pairs an express-only stop with
the nearest matching local stop within 60 m and writes a mutual `sib` field (49
stops in the 2026-11 data). The refresh checks the links.

### E2. Holiday service lives only in `calendar_dates`, and it is not Sunday service
**Dimension:** completeness · **Status: Worked around** (checked 2026-12-02)

In the feed valid 2026-09-30 to 10-31, Thanksgiving (Oct 12) added service 4
and removed weekday service 1 through `calendar_dates.txt`. Service 4 differed
from Sunday on 182 of 205 routes (Line 1's first train at Finch: 5:42, against 7:54 on Sunday). A
reader of `calendar.txt` alone shows Sunday times on holidays.

*Workaround:* since `6d4817925` (2026-09-27) the timetable is stored per
service, and `static/data/service-calendar.json` lists for each date the
services that run. Holidays get their own times, not Sunday's.

*Not re-observed:* the current Merged GTFS release (2026-11-01 to 12-19) has
no holiday in its window, and its `calendar_dates.txt` is empty (see E4). On
2026-12-02 neither TTC package had been refreshed since 2026-11-05, so no
release yet covers December 25. That release will show whether holidays still
come through `calendar_dates`.

### E3. The TTC Routes and Schedules resource became an empty zip (new 2026-11-26)
**Dimension:** completeness, timeliness · **Status: Fixed upstream** (2026-11-05; checked 2026-12-02)

On 2026-10-29 we found that the resource "TTC Routes and Schedules Data"
(package `ttc-routes-and-schedules`) was an empty 22-byte zip, two days before
the old feed ended on 2026-10-31 (our previous read, on 2026-10-25, got an HTTP
502). Our timetable refresh failed at "Failed to extract
ZIP file". Without a fix, every timetable time in rideTO would have stopped on
2026-11-01.

*Now:* on 2026-12-02 the resource is a 29 MB zip (29,042,816 bytes, refreshed
2026-11-05, unchanged since 2026-11-26), valid 2026-11-01 to 12-21, with all
eight files present. The old download URL still answers with a file of the
same size. The
package `merged-gtfs-ttc-routes-and-schedules` ("Complete GTFS", 67.5 MB,
refreshed 2026-11-04) is a separate build of the same network. The two differ:
the old package has no `feed_info.txt`, `levels.txt` or `pathways.txt`, its
`parent_station` column is empty on all 9,357 stops, and only 98 trip ids are
shared between them (104,164 and 104,068 trips).

*Workaround:* `scripts/gtfs-source.ts` (PR #264, 2026-10-31) looks up the
"Complete GTFS" resource through the CKAN API on each run and rejects any
download under 1 MB, any broken zip, and any zip missing a required file. The
old URL is a last fallback.

### E4. The Merged GTFS folds school and extra trips into weekday service (new 2026-11-26)
**Dimension:** validity, consistency · **Status: Still present** (checked 2026-12-02)

Both packages were downloaded again on 2026-12-02 (unchanged since 2026-11-04
and 11-05) and every number below was recounted.

In the TTC Routes and Schedules package, 127 trips run on listed dates only:
115 school trips on 41 routes (service 401), 6 extra trips on 17, 46 and 80
(501) and 6 on 903 (2901). Each runs on 35 school days, 2026-11-02 to 12-18.
In the Merged GTFS package for the same period those services do not exist,
and `calendar_dates.txt` has only its header. On all 43 affected routes the
merged weekday trip count equals the old weekday count plus these date-only
trips, so they now run every weekday in `calendar.txt`, to 2026-12-21.

Three other date-only services (4401, 4501, 7001) become weekly patterns in
the merged `calendar.txt`. They match their listed dates, except that 4401
(Monday, Wednesday, Thursday) also gains Monday 2026-12-21.

*Impact:* in this release the only extra day is Monday 2026-12-21, which falls
after the feed's own end date. In a release that spans a school break, an app
reading the merged feed would show school trips on days they do not run.

*Also:* `feed_info.txt` ends 2026-12-19, while `calendar.txt` runs to
2026-12-21. rideTO uses the earlier date and says "Can't confirm" after it.

## F. open.toronto.ca catalogue

### F1. The GTFS-Realtime catalogue entry describes alerts only (new 2026-11-26)
**Dimension:** completeness (metadata) · **Status: Still present** (checked 2026-12-02)

The dataset `ttc-gtfs-realtime-gtfs-rt` is titled "TTC GTFS-Realtime (GTFS-RT)
Service Disruptions" and describes only alerts. Its one resource is the bare
host `https://gtfsrt.ttc.ca`, and its "last refreshed" date is 2025-10-14.
All three were unchanged on 2026-12-02.

The host serves much more. Its own index page and release notes list trip
updates, subway trip updates (added in release 3.4.1, 2026-06-10), modified
trip updates, trip modifications and vehicle positions (added 3.0.0,
2026-01-06). The latest release is 3.4.5 (2026-10-02). On 2026-12-02
`/trips/update` answered with 1,876 trip updates (6.6 MB as text),
`/trips/subway` with 120 subway trip updates, and `/vehicles/position` with
110 KB of vehicle positions (binary).

*Impact:* surface arrivals are catalogued, but elsewhere: the entry "TTC
BusTime Real-Time Next Vehicle Arrival (NVAS)" points to bustime.ttc.ca, and
the retired NextBus entry (C5) points to it. No catalogue entry describes
gtfsrt.ttc.ca's trip updates keyed to public stop codes, its vehicle
positions, or its subway trip updates, and the BusTime entry describes
surface vehicles (buses and streetcars) only. A developer looking in the
portal for live subway arrivals will not find them. (Corrected 2026-12-02:
the earlier text said the portal offered only the retired NextBus entry and
this one, and missed the BusTime entry.)

## Out of scope

GO Transit and UP Express data come from Metrolinx, not the City, and are not
in this register. rideTO's notes on them are in `docs/go-alerts-data-check.md`
and `docs/go-transit-api.md`.
