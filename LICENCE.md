# Licence

This licence covers the rideTO TTC service alert archive, version 1.5.1 (the
`gtfsrt` build: `manifest.json` `field_set: "gtfsrt"`, `scope: "open-feed"`).

This dataset has two parts with different owners, and one small program.

## 1. The TTC's data: Open Government Licence - Toronto

The alert text (`header_text`, `description_text`, `ttc_description`), the TTC alert ids
(`ttc_id`) and the active periods (`active_period_start`,
`active_period_end`) are the Toronto Transit Commission's.

The TTC publishes the same alerts as open data on open.toronto.ca, in the
data set "TTC GTFS-Realtime (GTFS-RT) Service Disruptions" (feed
`gtfsrt.ttc.ca`), under the **Open Government Licence - Toronto**
(https://open.toronto.ca/open-data-licence/). This dataset
keeps only fields that data set also carries (`ttc_description` is its
`description_text`), and only kinds of alert rideTO found there. rideTO collected them from the TTC's `alerts.ttc.ca` feed. On
2026-12-01 every wording of these kinds that rideTO saw there (56 of 56) was
also in the GTFS-RT feed. That check covers ten hours of one day, not the
earlier months: README.md, "What is left out, and why", gives the numbers and
the limits.

Credit, as the licence asks:

> Contains information licensed under the Open Government Licence – Toronto.
> Source: Toronto Transit Commission.

The licence does not cover the TTC's or the City's names, logos or other
official marks.

Fields that only the `alerts.ttc.ca` feed has (the TTC's `lastUpdated` time,
planned-closure windows and the feed's raw time strings) are not in this
dataset. Neither are the kinds of notice that were only there: service
resumed notices, back in service notices and slow zones.

## 2. rideTO's additions: CC BY 4.0

rideTO's own work in this dataset is licensed under **Creative Commons
Attribution 4.0 International (CC BY 4.0)**,
https://creativecommons.org/licenses/by/4.0/. That covers: the parsed fields
(`alert_kind`, `effect`, `categories`, `affected_routes`), `observed_at`, the
ids (`revision_id`, `alert_id`), the `back_in_service` and `deactivated`
events, the flags and counts (`mass_deactivation`,
`repeats_folded`), the per-alert summary fields rideTO computes, the rows of
`outages.csv` apart from the TTC's text in them, the reviewed
values and reasons in `corrections.csv`, and the documentation, including the
flags described in KNOWN_ISSUES.md.

Credit: "rideTO TTC service alert archive".

## 3. The check script: MIT

`verify.py` is a program, not data, so it has a software licence:

> Copyright (c) 2026 rideTO
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## No warranty

The data is provided as is, without warranty of any kind. Read
KNOWN_ISSUES.md. rideTO is not the TTC and is not endorsed by it; this is
not an official TTC record and should not be used for safety-critical
decisions.
