# Data dictionary

Times are strings in ISO 8601 with the Toronto UTC offset (`-04:00` in
summer, `-05:00` in winter), millisecond precision. Empty values are `null`
in JSON and an empty cell in CSV. In CSV, list fields are joined with `|`
and booleans are `true` or `false`.

Source column: **TTC** = from the TTC feed as published; **TTC, fixed** =
TTC time with rideTO's A1 correction (KNOWN_ISSUES.md, issue 1); **rideTO**
= made by rideTO.

## Two field sets

The tables below list every field of the `full` build. The `gtfsrt` build
(`manifest.json` `field_set: "gtfsrt"`, the one meant for publication) keeps
only fields with an equivalent in the TTC's GTFS-RT alerts feed, plus
rideTO's metadata. It **leaves out**:

| Field | Why |
|---|---|
| `feed_updated_at`, `first_feed_updated_at` | The TTC's `lastUpdated`; GTFS-RT alerts have no such field. |
| `feed_updated_at_raw`, `active_period_start_raw`, `active_period_end_raw` | The `alerts.ttc.ca` fake-Z strings; GTFS-RT uses plain POSIX times. |
| `content_hash` | It also covers left-out fields. |
| `a1_corrected` | The A1 fix only ever changed left-out values. |

And it **changes**: `active_period_start`/`active_period_end` (and the
summary's `last_active_period_*`) are null for `scheduled` alerts, whose
windows come from `alerts.ttc.ca` childAlerts closure times. For `alert`
kind rows (from 2026-09-30) they are the feed's active period, which is what
GTFS-RT's `active_period` carries. `manifest.json` lists the exact fields of
each build in `revision_fields` and `alert_fields`.

GTFS-RT equivalents of the kept TTC fields: `ttc_id` is the entity `id`;
`header_text` is `header_text`; `ttc_description` is the TTC's
`description_text` (`description` in the website feed rideTO read);
`description_text` here is rideTO's copy of the header, not the TTC's
description (see its row below); `active_period_*` is `active_period`; `affected_routes`
is rideTO's reading of the alert's route (GTFS-RT `informed_entity`
`route_id`, written `1` there and `Line 1` here; for elevators it is the
station, where GTFS-RT gives `stop_id`s). `effect` and `categories`
are rideTO's own classification, not the GTFS-RT `effect` enum.

## Revisions (`revisions/**/*.jsonl.gz`, `revisions.csv`)

One row per event. Rows are ordered by `observed_at`, then `revision_id`.

| Field | Type | Meaning | Example | Source |
|---|---|---|---|---|
| `revision_id` | integer | Unique id of the row. Never reused. Folded repeats keep the id of the first row. | `1676` | rideTO |
| `alert_id` | string | rideTO's id for the alert, stable across its revisions. | `ttc-scheduled-1-line1yongeuniversitytherewillbenosubways-73603` | rideTO |
| `alert_kind` | string | Kind of alert, from `alert_id`: `alert` (service alert), `scheduled` (planned closure), `elev` (elevator or escalator). Some rows are filed as the wrong one of the first two: `corrections.csv` lists them (KNOWN_ISSUES.md, issue 8). | `scheduled` | rideTO |
| `ttc_id` | string or null | The TTC's own alert id, for `alert` and `scheduled` kinds only. An alert about several branches has one id per branch: `77646`, `77646-1`, `77646-2`. Keep it as text. To count alerts, use the part before the hyphen (KNOWN_ISSUES.md, issue 14). Cut short on some rows before 1.4.1 (issue 15). | `73603`, `77646-1` | TTC |
| `event` | string | `revision` (new or changed content), `back_in_service` (rideTO saw the elevator or escalator reported back in service; no text) or `deactivated` (the alert left the feed). | `revision` | rideTO |
| `observed_at` | time | When rideTO's poll wrote the row. See METHODOLOGY.md. | `2026-08-10T21:06:00.536-04:00` | rideTO |
| `feed_updated_at` | time or null | The TTC's `lastUpdated` for this content. Null on `deactivated` rows. | `2026-08-06T11:13:06.087-04:00` | TTC, fixed |
| `feed_updated_at_raw` | string or null | The same time as the TTC feed writes it: Toronto wall clock with a fake `Z`. Rebuilt from the instant. | `2026-08-06T11:13:06.087Z` | TTC |
| `active_period_start` | time or null | Start of the alert's active period, when the feed gives one. In the `gtfsrt` build (1.5.1) it is null on every planned closure (`scheduled`) and elevator row, and set on every `alert` revision row from 2026-09-30 22:42 Toronto time on (3,900 rows). Null on all rows before that. In the `full` build it also holds the closure window of planned closures. | `2026-09-30T06:24:23.000-04:00` (revision 15667) | TTC, fixed |
| `active_period_start_raw` | string or null | The same, as the TTC feed writes it. | `2026-08-10T23:59:00.000Z` | TTC |
| `active_period_end` | time or null | End of the active period, when the feed gives one. In the `gtfsrt` build (1.5.1) it is set on 240 `alert` rows only; in the `full` build it also holds the end of planned closure windows. | `2026-10-01T02:47:00.000-04:00` (revision 15667) | TTC, fixed |
| `active_period_end_raw` | string or null | The same, as the TTC feed writes it. | `2026-08-11T03:30:00.000Z` | TTC |
| `header_text` | string or null | The alert text. Cut at 500 characters (one row reaches the limit). Null on `deactivated` and `back_in_service` rows. | `29 Dufferin: Detour southbound via Lawrence Ave W, Caledonia Rd and Glencairn Ave due to a collision.` | TTC |
| `description_text` | string or null | A copy of the header: rideTO's poller stored the header here, not the TTC's description. Equal to `header_text` in every row but one, where it is null (KNOWN_ISSUES.md, issue 6). Kept so that 1.0.0 readers keep working. For the TTC's own longer text, use `ttc_description`. | as above | TTC |
| `ttc_description` | string or null | The TTC's own description of the alert, as the feed sent it (spaces at the ends removed), recovered from rideTO's raw copies of the feed. Null when the TTC sent none, or sent the header again, or when the row cannot be matched to a raw copy with certainty. **Always null before 2026-10-18 00:20 Toronto time**: rideTO did not keep the feed's raw items before then, so that text is lost. Null on `deactivated` and `back_in_service` rows. It is the TTC's text, not checked by rideTO: it can describe a part of the disruption the header does not (which routes are diverted, where shuttles run), and the TTC can edit it without changing the header. See KNOWN_ISSUES.md, issue 12, for how rows are matched, which ones are left null and why, and for service resumed notices, which often carry the old disruption's description. | `Surface routes redirected away from Keele Station.` (revision 21968) | TTC |
| `effect` | string or null | rideTO's main effect: `ACCESSIBILITY_ISSUE`, `DETOUR`, `NO_SERVICE`, `SIGNIFICANT_DELAYS`, `SCHEDULED_CLOSURE`, `SHUTTLE`, `LIMITED_SERVICE`, `DISRUPTION`, `REDUCED_SERVICE`. | `DETOUR` | rideTO |
| `categories` | list of strings or null | rideTO's categories: `ACCESSIBILITY`, `DIVERSION`, `SERVICE_DISRUPTION`, `DELAY`, `SCHEDULED_CLOSURE`, `LIMITED_SERVICE`, `SHUTTLE`. | `["DIVERSION"]` | rideTO |
| `affected_routes` | list of strings or null | Routes, lines or (for elevators) stations the alert is about, as rideTO parsed them. | `["29"]`, `["Line 1"]`, `["Laird"]` | rideTO |
| `content_hash` | string or null | Hash of the alert content (not of `lastUpdated`). Equal hashes mean equal content. Null on `deactivated` rows. | `2f845decfcbb500c85868fa8cbace0fc` | rideTO |
| `repeats_folded` | integer | How many identical following revisions were folded into this row (KNOWN_ISSUES.md, issue 5). 0 for most rows. | `0` | rideTO |
| `a1_corrected` | boolean | True when this row's TTC times were corrected for the early A1 storage bug. | `false` | rideTO |
| `mass_deactivation` | boolean | True on a `deactivated` row from a poll that ended 20 or more alerts at once: a feed outage, not a real end (KNOWN_ISSUES.md, issue 3). | `false` | rideTO |

## Alerts (`alerts.jsonl.gz`, `alerts.csv`)

One row per `alert_id`, built from its published revision rows. Ordered by
`first_observed_at`, then `alert_id`.

| Field | Type | Meaning | Example | Source |
|---|---|---|---|---|
| `alert_id` | string | As in revisions. | `ttc-alert-29-29dufferindetoursouthboundvialawrenceavew-73987` | rideTO |
| `alert_kind` | string | As in revisions. | `alert` | rideTO |
| `ttc_id` | string or null | As in revisions. | `73987` | TTC |
| `first_observed_at` | time | `observed_at` of the alert's first row. | `2026-08-12T14:19:01.625-04:00` | rideTO |
| `last_observed_at` | time | `observed_at` of the alert's last row. | `2026-08-12T14:29:00.709-04:00` | rideTO |
| `start_unknown` | boolean | True when the first row is a deactivation: the alert started before the archive (KNOWN_ISSUES.md, issue 2). | `false` | rideTO |
| `status_at_snapshot` | string | `ended` if the last row is a deactivation or `back_in_service`; `end_not_recorded` if it had left the feed but no end was written (KNOWN_ISSUES.md, issue 11); else `active` (still in the feed at the end of the snapshot). | `ended` | rideTO |
| `ended_at` | time or null | `observed_at` of the last row, when `ended`. Per `alert_id`, not per outage: see the note below the table. | `2026-08-12T14:29:00.709-04:00` | rideTO |
| `observed_minutes` | integer or null | Minutes from `first_observed_at` to `ended_at`, rounded. Null when not `ended`. Per `alert_id`, not per outage: see the note below the table. | `10` | rideTO |
| `duration_flags` | list of strings | From 1.4.1. Why `observed_minutes` is not how long the disruption lasted. Empty when nothing is known to be wrong with it, and when there is no duration. `start_unknown`: it began before the archive. `ended_in_feed_outage`: the last row is a feed outage, not a real end. `includes_gap`: it ended and came back, and the minutes in between are counted (most elevators and escalators with more than one outage). | `["includes_gap"]` | rideTO |
| `revision_count` | integer | Published `revision` rows (after folding). | `1` | rideTO |
| `deactivation_count` | integer | `deactivated` rows. More than 1 means the alert left and came back. | `1` | rideTO |
| `mass_deactivation_count` | integer | How many of those were feed outages. | `0` | rideTO |
| `first_header_text` | string or null | Text of the first revision. | `29 Dufferin: Detour southbound via ...` | TTC |
| `last_header_text` | string or null | Text of the last revision. | as above | TTC |
| `effects` | list of strings | Distinct `effect` values, in order of first appearance. | `["DETOUR"]` | rideTO |
| `categories` | list of strings | Distinct categories, in order of first appearance. | `["DIVERSION"]` | rideTO |
| `affected_routes` | list of strings | Distinct affected routes, in order of first appearance. | `["29"]` | rideTO |
| `first_feed_updated_at` | time or null | `feed_updated_at` of the first revision. | `2026-08-12T14:17:49.270-04:00` | TTC, fixed |
| `last_active_period_start` | time or null | `active_period_start` of the last revision. | `null` | TTC, fixed |
| `last_active_period_end` | time or null | `active_period_end` of the last revision. | `null` | TTC, fixed |

**`first_observed_at`, `ended_at` and `observed_minutes` are per id, not per
outage.** An elevator with a TTC elevator code keeps one `alert_id` (for
example `ttc-elev-3S2L-stclairwest`) across every outage, and an escalator id
comes back when the TTC posts the same text again. For those ids these
fields run from the first outage to the end of the last one, including the
time the elevator or escalator worked: for elevators the median
`observed_minutes` is 1,303 hours, while the median outage is 2.7 hours. For
outages and their lengths, use `outages.csv` (KNOWN_ISSUES.md, issue 13). For
service alerts and planned closures, which keep the TTC's own alert id, they
are one alert's span, still subject to feed outages (issue 3).

## Outages (`outages.csv`)

From 1.5.0. One row per outage of one elevator or escalator, made from the
revision rows (KNOWN_ISSUES.md, issue 13, says how). Ordered by `started_at`,
or by `ended_at` when the start is not known.

| Field | Type | Meaning | Example | Source |
|---|---|---|---|---|
| `outage_id` | integer | Unique id: the `revision_id` of the outage's first row. It stays the same when a later release adds the end. | `12` | rideTO |
| `equipment_type` | string | `elevator` or `escalator`. | `escalator` | rideTO |
| `equipment_code` | string or empty | The TTC's code for it: from the `alert_id` when it has one, otherwise from the text. Lines 5 and 6 use short codes (`1`, `ELV01-A`) that repeat from station to station, and one can be both an elevator and an escalator, so use it together with `station` and `equipment_type`. Empty when the TTC gave none. For a few outages it comes from the place the text names (KNOWN_ISSUES.md, issue 13). | `9S1E` | TTC |
| `station` | string | The station the text names. | `Sheppard West` | TTC |
| `started_at` | time or empty | When rideTO first saw it. Empty when the start was not recorded. | `2026-08-09T13:00:01.238-04:00` | rideTO |
| `ended_at` | time or empty | When rideTO saw it end. Empty when no end was seen. | `2026-08-09T23:07:00.498-04:00` | rideTO |
| `duration_minutes` | integer or empty | Minutes from `started_at` to `ended_at`, rounded: how long rideTO saw the outage in the feed, not how long the repair took. Empty when either is. | `607` | rideTO |
| `duration_flags` | list of strings | `start_unknown`: only the end was recorded. `feed_outage_during`: the TTC's feed failed at least once between its start and its end, so it may be two outages, or shorter than it looks. | `feed_outage_during` | rideTO |
| `status` | string | `ended`, `open` (still in the feed at the end of the release) or `end_unknown` (it left the feed, but nobody saw when). | `ended` | rideTO |
| `ended_by` | string or empty | `back_in_service`: the TTC posted that it was back. `left_feed`: the alert went away. | `left_feed` | rideTO |
| `revision_count` | integer | How many texts it had. 0 when only its end was recorded. | `1` | rideTO |
| `alert_ids` | list of strings | The `alert_id`s it went by. | `ttc-elev-nonttc-8052a7b640d6` | rideTO |
| `end_revision_id` | integer or empty | The row that ended it. | `269` | rideTO |
| `first_header_text`, `last_header_text` | string or empty | Its first and last text, often with the reason and the date the TTC expects it back. | `Sheppard West: Escalator 9S1E out of service from ...` | TTC |

## Corrections (`corrections.csv`)

From 1.4.1. One row per `revision` row that rideTO filed as the wrong kind,
going by its own text (KNOWN_ISSUES.md, issue 8). To use it, match on
`revision_id` and take the reviewed values (README.md has an example). The rows in `revisions.*` and `alerts.*` keep the values they were
stored with; nothing is changed there.

| Field | Meaning | Example |
|---|---|---|
| `revision_id`, `alert_id`, `ttc_id`, `observed_at`, `affected_routes` | As in revisions. | `21080` |
| `published_alert_kind`, `published_effect`, `published_categories` | What `revisions.*` says. | `scheduled`, `SCHEDULED_CLOSURE`, `SCHEDULED_CLOSURE` |
| `reviewed_alert_kind`, `reviewed_effect`, `reviewed_categories` | What the row should say: the values rideTO's parser gives the same words today or, for `planned_work_filed_as_live`, the ones it gives the same notice when the TTC writes "planned track work". | `alert`, `SIGNIFICANT_DELAYS`, `DELAY` |
| `reason` | `live_incident_filed_as_planned` (a Line 5 or 6 incident, misread because its text names the company that maintains the line), `delay_filed_as_closure` (a delay put down to planned work) or, from 1.5.1, `planned_work_filed_as_live` (planned subway work the TTC called something else, such as "infrastructure upgrades"). | `delay_filed_as_closure` |

## Manifest (`manifest.json`)

| Field | Meaning |
|---|---|
| `dataset`, `dataset_version`, `schema_version` | Names and versions. The schema version changes only when fields change. |
| `generated_at` | When the files were built. In UTC (`Z`), except in 1.5.0, which gives the same moment in Toronto time (`-05:00`). |
| `time_zone` | `America/Toronto`. |
| `text_included` | False for a text-free build (TTC text fields left null). |
| `field_set` | `gtfsrt` or `full` (see above). |
| `scope` | `open-feed` (only kinds also in the GTFS-RT feed) or `all`. |
| `revision_fields`, `alert_fields`, `outage_fields`, `correction_fields` | The fields this build's files hold, in order. |
| `coverage` | First and last day and time, and `until_exclusive`, the snapshot's end. |
| `stats` | Row counts: source rows, folded repeats, published rows, alerts, corrected and flagged rows. Folded repeats have two totals: `repeats_folded_published`, the sum of `repeats_folded` in these files, and `repeats_folded_including_dropped`, which also counts repeats of rows the open-feed scope leaves out (KNOWN_ISSUES.md, issue 5); before 1.1.1 the second was called `repeats_folded`. `corrections` (from 1.4.1) and `outages` (from 1.5.0) count the rows of `corrections.csv` and `outages.csv`. `inferred_ends_left_out` (from 1.2.0) counts the end rows rideTO's database inferred rather than observed, which are left out (KNOWN_ISSUES.md, issue 11). `stats.ttc_description` has the description join's counts: when capturing started (`captured_from`), rows before and since then, rows with a description, and the `revision_id`s left null because they could not be matched (`revisions_unmatched`) or because the description changed while the row stood (`revisions_description_changed`). |
| `files[]` | Every file with `path`, `rows` (null for documents), `bytes` and `sha256`. |
