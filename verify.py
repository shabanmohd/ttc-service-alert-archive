#!/usr/bin/env python3
"""Check a release of the TTC service alert archive yourself.

    python3 verify.py            check the folder this file is in
    python3 verify.py FOLDER     check another release

It reads only the downloaded files: no network, no database, nothing to
install (Python 3.8 or later). It is not the program that builds the archive:
it works the summaries out again from the event rows, by the rules written in
KNOWN_ISSUES.md and DATA_DICTIONARY.md, and compares.

What it cannot tell you: whether one of those rules is wrong, whether rideTO
saw everything the TTC posted, whether a correction is the right one, or
whether the TTC was right. And someone who changes a file can change the
manifest too, so download a release from
https://github.com/shabanmohd/ttc-service-alert-archive.

It exits with 0 when every check passes and 1 when one fails.

Licence: MIT (LICENCE.md, part 3).
"""
import csv
import gzip
import hashlib
import json
import os
import re
import sys
import zlib
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

csv.field_size_limit(10 ** 9)

ENDS = ("deactivated", "back_in_service")
FEED_OUTAGE_MIN = 20  # this many alerts ending in one reading is a failed feed
SAME_OUTAGE = 90  # seconds between two records of one machine that are one outage
# What each schema_version added. A release must have all of it up to its own,
# whatever its manifest says: a manifest can lose a file or a column too.
FILES_SINCE = {
    1: ["alerts.csv", "alerts.jsonl.gz", "revisions.csv", "README.md", "DATA_DICTIONARY.md", "KNOWN_ISSUES.md",
        "METHODOLOGY.md", "LICENCE.md", "CHANGELOG.md"],
    3: ["corrections.csv", "DATA_QUALITY_REGISTER.md"],
    4: ["outages.csv", "verify.py"],
}
COLUMNS_SINCE = {
    "revision_fields": {
        1: ["revision_id", "alert_id", "alert_kind", "ttc_id", "event", "observed_at", "active_period_start",
            "active_period_end", "header_text", "description_text", "effect", "categories", "affected_routes",
            "repeats_folded", "mass_deactivation"],
        2: ["ttc_description"],
    },
    "alert_fields": {
        1: ["alert_id", "alert_kind", "ttc_id", "first_observed_at", "last_observed_at", "start_unknown",
            "status_at_snapshot", "ended_at", "observed_minutes", "revision_count", "deactivation_count",
            "mass_deactivation_count", "first_header_text", "last_header_text", "effects", "categories",
            "affected_routes", "last_active_period_start", "last_active_period_end"],
        3: ["duration_flags"],
    },
    "correction_fields": {
        3: ["revision_id", "alert_id", "ttc_id", "observed_at", "affected_routes", "published_alert_kind",
            "published_effect", "published_categories", "reviewed_alert_kind", "reviewed_effect",
            "reviewed_categories", "reason"],
    },
    "outage_fields": {
        4: ["outage_id", "equipment_type", "equipment_code", "station", "started_at", "ended_at", "duration_minutes",
            "duration_flags", "status", "ended_by", "revision_count", "alert_ids", "end_revision_id",
            "first_header_text", "last_header_text"],
    },
}
NEWEST_SCHEMA = 4


# ---- reading ---------------------------------------------------------------

def read_csv(path, fields):
    """The columns, the rows, and what is wrong with the table's shape."""
    with open(path, encoding="utf-8", newline="") as f:
        head, *rows = csv.reader(f)
    problems = [] if head == fields else ["the columns are not the manifest's"]
    problems += ["row %d has %d cells, there are %d columns" % (n, len(r), len(head))
                 for n, r in enumerate(rows, 1) if len(r) != len(head)]
    return head, [dict(zip(head, r)) for r in rows], problems


def read_jsonl_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def as_cell(value):
    """A JSON value as the CSV files write it."""
    if value is None:
        return ""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, list):
        return "|".join(str(v) for v in value)
    return str(value)


def when(text):
    """An ISO time with an offset, as a moment in time."""
    return datetime.strptime(text[:-3] + text[-2:], "%Y-%m-%dT%H:%M:%S.%f%z")


def midnight(day):
    """The first moment of a Toronto day, as the manifest writes it."""
    for hours in (-4, -5):
        if toronto_offset(datetime(day.year, day.month, day.day, tzinfo=timezone(timedelta(hours=hours)))) == hours:
            return "%sT00:00:00-%02d:00" % (day, -hours)


def toronto_offset(moment):
    """Toronto's hours from UTC: summer time runs from the second Sunday of
    March to the first Sunday of November, changing at 2 a.m."""
    utc = moment.astimezone(timezone.utc)

    def sunday(month, nth, utc_hour):
        first = date(utc.year, month, 1)
        day = first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (nth - 1))
        return datetime(day.year, day.month, day.day, utc_hour, tzinfo=timezone.utc)

    return -4 if sunday(3, 2, 7) <= utc < sunday(11, 1, 6) else -5


def minutes(start, end):
    return int((when(end) - when(start)).total_seconds() / 60 + 0.5)


def distinct(lists):
    out = []
    for values in lists:
        for v in values or []:
            if v is not None and v not in out:
                out.append(v)
    return out


# ---- working the summaries out again ---------------------------------------

def summarize(rows):
    """One alerts.* row from an alert's event rows, in order."""
    first, last = rows[0], rows[-1]
    texts = [r for r in rows if r["event"] == "revision"]
    left = [r for r in rows if r["event"] == "deactivated"]
    ended = last["event"] in ENDS
    flags = []
    if ended:
        if first["event"] == "deactivated":
            flags.append("start_unknown")
        if last["mass_deactivation"]:
            flags.append("ended_in_feed_outage")
        if any(r["event"] in ENDS and not r["mass_deactivation"] for r in rows[:-1]):
            flags.append("includes_gap")
    return {
        "alert_id": first["alert_id"],
        "alert_kind": first["alert_kind"],
        "ttc_id": first["ttc_id"],
        "first_observed_at": first["observed_at"],
        "last_observed_at": last["observed_at"],
        "start_unknown": first["event"] == "deactivated",
        "status_at_snapshot": "ended" if ended else "active",
        "ended_at": last["observed_at"] if ended else None,
        "observed_minutes": minutes(first["observed_at"], last["observed_at"]) if ended else None,
        "duration_flags": flags,
        "revision_count": len(texts),
        "deactivation_count": len(left),
        "mass_deactivation_count": sum(r["mass_deactivation"] for r in left),
        "first_header_text": texts[0]["header_text"] if texts else None,
        "last_header_text": texts[-1]["header_text"] if texts else None,
        "effects": distinct([r["effect"]] for r in texts),
        "categories": distinct(r["categories"] for r in texts),
        "affected_routes": distinct(r["affected_routes"] for r in texts),
        "last_active_period_start": texts[-1]["active_period_start"] if texts else None,
        "last_active_period_end": texts[-1]["active_period_end"] if texts else None,
    }


def machine(alert_id, text):
    """(type, station, code, place) of "Union: Elevator 7Y2L out of service
    between X and Y due to ...". The code in the alert_id is the TTC's own."""
    code = None
    if not alert_id.startswith("ttc-elev-nonttc-"):
        code = alert_id[len("ttc-elev-"):].rsplit("-", 1)[0]
    station, colon, rest = (text or "").partition(":")
    words = rest.split()
    if not colon or not words or words[0] not in ("Elevator", "Escalator"):
        return None, None, code, None
    if len(words) > 1 and words[1] != "out" and re.match(r"[0-9A-Z][0-9A-Z-]*$", words[1]):
        code = code or words[1]
    _, said, place = rest.partition(" out of service ")
    place = re.split(r"\s+(?:due to|while)\b|\.(?:\s|$)", place)[0].lower() if said else None
    return words[0].lower(), station.strip(), code, place or None


def outages(by_alert, no_end):
    """Every outage, from the elevator and escalator event rows.

    First the stretches each alert_id was in the feed, then the stretches of
    one machine joined when they overlap or nearly touch."""
    everything = [r for rows in by_alert.values() for r in rows]
    failures = sorted({when(r["observed_at"]) for r in everything if r["mass_deactivation"]})
    codes_at = defaultdict(set)
    for r in everything:
        if r["alert_kind"] == "elev" and r["event"] == "revision":
            kind, station, code, place = machine(r["alert_id"], r["header_text"])
            if kind and code and place:
                codes_at[kind, station, place].add(code)
    stretches = defaultdict(list)
    for alert_id, rows in by_alert.items():
        if rows[0]["alert_kind"] != "elev":
            continue
        known = next((r["header_text"] for r in rows if r["event"] == "revision"), None)
        start, texts, feed_outage, found = None, [], False, []

        def close(end, status):
            found.append(dict(id=alert_id, start=start, end=end, status=status, texts=texts,
                              feed_outage=feed_outage, what=machine(alert_id, texts[0] if texts else known)))

        for r in rows:
            if r["event"] == "revision":
                start = start or r
                known = r["header_text"]
                texts = texts + [known]
            elif not r["mass_deactivation"]:
                close(r, "ended")
                start, texts, feed_outage = None, [], False
            elif start:
                feed_outage = True
        if start:
            close(None, "end_unknown" if alert_id in no_end or rows[-1]["event"] != "revision" else "open")
        for s in found:
            kind, station, code, place = s["what"]
            there = codes_at.get((kind, station, place), ())
            if not code and len(there) == 1:
                code = next(iter(there))
            s["what"] = kind, station, code
            stretches[(kind, station, "code", code) if kind and code else (kind, station, "at", place) if place else alert_id].append(s)

    never = datetime.max.replace(tzinfo=timezone.utc)
    out = []
    for group in stretches.values():
        for s in group:
            s["from"] = when((s["start"] or s["end"])["observed_at"])
            s["to"] = never if s["status"] == "open" else when(s["end"]["observed_at"]) if s["end"] else s["from"]
        group.sort(key=lambda s: (s["from"], s["to"], s["id"]))
        joined = []
        for s in group:
            if joined and (joined[-1]["to"] == never or (s["from"] - joined[-1]["to"]).total_seconds() <= SAME_OUTAGE):
                joined[-1]["parts"].append(s)
                if s["to"] > joined[-1]["to"]:
                    joined[-1].update(to=s["to"], last=s)
            else:
                joined.append(dict(parts=[s], to=s["to"], last=s))
        for j in joined:
            parts, start, end = j["parts"], j["parts"][0]["start"], j["last"]["end"]
            texts = [t for p in parts for t in p["texts"]]
            kind, station, code = parts[0]["what"]
            failed = any(p["feed_outage"] for p in parts)
            if start and j["last"]["status"] != "end_unknown":
                failed = failed or any(parts[0]["from"] <= t <= j["to"] for t in failures)
            out.append({
                "outage_id": (start or parts[0]["end"])["revision_id"],
                "equipment_type": kind,
                "equipment_code": code,
                "station": station,
                "started_at": start and start["observed_at"],
                "ended_at": end and end["observed_at"],
                "duration_minutes": minutes(start["observed_at"], end["observed_at"]) if start and end else None,
                "duration_flags": ([] if start else ["start_unknown"])
                + (["feed_outage_during"] if failed else []),
                "status": j["last"]["status"],
                "ended_by": end and ("back_in_service" if end["event"] == "back_in_service" else "left_feed"),
                "revision_count": len(texts),
                "alert_ids": distinct([p["id"]] for p in parts),
                "end_revision_id": end and end["revision_id"],
                "first_header_text": texts[0] if texts else None,
                "last_header_text": texts[-1] if texts else None,
            })
    out.sort(key=lambda o: (when(o["started_at"] or o["ended_at"]), o["outage_id"]))
    return out


# ---- the checks ------------------------------------------------------------

class Report:
    def __init__(self):
        self.passed, self.failed = 0, 0

    def check(self, what, problems, detail=""):
        """problems: a list; empty is a pass."""
        problems = list(problems)
        self.passed += not problems
        self.failed += bool(problems)
        print("%s  %s%s" % ("FAIL" if problems else "ok  ", what, " (%s)" % detail if detail else ""))
        for p in problems[:5]:
            print("        %s" % (p,))
        if len(problems) > 5:
            print("        and %d more" % (len(problems) - 5))

    def skip(self, what):
        print("--    %s" % what)


def table_differences(fields, want, got, key):
    """Where two tables of cells differ, by row key."""
    if len(want) != len(got):
        yield "%d rows expected, %d found" % (len(want), len(got))
    for a, b in zip(want, got):
        bad = [f for f in fields if as_cell(a.get(f)) != as_cell(b.get(f))]
        if bad:
            yield "%s %s: %s" % (key, as_cell(b.get(key)), ", ".join(bad))


def verify(folder):
    at = lambda name: os.path.join(folder, *name.split("/"))
    report = Report()
    with open(at("manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    stats, cover = manifest["stats"], manifest["coverage"]
    listed = {f["path"]: f for f in manifest["files"]}
    print("TTC service alert archive %s, %s to %s\n" % (manifest["dataset_version"], cover["first_day"], cover["last_day"]))

    # The files are the published ones
    schema = manifest["schema_version"]
    problems = ["%s is not in the manifest, and a release of schema %s has one" % (name, schema)
                for since, names in FILES_SINCE.items() if since <= schema for name in names if name not in listed]
    report.check("The release lists every file its kind must have", problems)
    if problems:
        print("\nStopped: this is not a whole release.")
        return 1
    if schema > NEWEST_SCHEMA:
        report.skip("This release is newer than this script (schema %s): use the verify.py that came with it" % schema)
    problems = ["%s twice in %s" % (c, table) for table in COLUMNS_SINCE for c, n in Counter(manifest.get(table, [])).items() if n > 1]
    problems += ["%s is not in %s, and a release of schema %s has it" % (c, table, schema)
                 for table, added in COLUMNS_SINCE.items() for since, names in added.items() if since <= schema
                 for c in names if c not in manifest.get(table, [])]
    report.check("Every table has the columns its kind must have", problems)
    if problems:
        print("\nStopped: this is not a whole release.")
        return 1
    problems = ["%s is in the manifest %d times" % (p, n) for p, n in Counter(f["path"] for f in manifest["files"]).items() if n > 1]
    for path, f in listed.items():
        if not os.path.exists(at(path)):
            problems.append("%s is missing" % path)
            continue
        if os.path.getsize(at(path)) != f["bytes"]:
            problems.append("%s has %d bytes, the manifest says %s" % (path, os.path.getsize(at(path)), f["bytes"]))
        with open(at(path), "rb") as data:
            if hashlib.sha256(data.read()).hexdigest() != f["sha256"]:
                problems.append("%s does not match its checksum" % path)
    report.check("Every file is there, with its size and checksum", problems, "%d files" % len(listed))
    if any("missing" in p for p in problems):
        print("\nStopped: files are missing. Download the whole release.")
        return 1
    extra = []
    for base, folders, names in os.walk(folder):
        folders[:] = [d for d in folders if not d.startswith(".") and d != "__pycache__"]
        for n in names:
            path = os.path.relpath(os.path.join(base, n), folder).replace(os.sep, "/")
            if path not in listed and path != "manifest.json" and not n.startswith("."):
                extra.append("%s is not in the manifest" % path)
    report.check("No file is there that the release does not list", extra)

    # The event rows
    days = sorted(p for p in listed if p.startswith("revisions/"))
    events, problems = [], []
    for path in days:
        rows = read_jsonl_gz(at(path))
        if len(rows) != listed[path]["rows"]:
            problems.append("%s has %d rows, the manifest says %d" % (path, len(rows), listed[path]["rows"]))
        day = path[-len("2026-01-01.jsonl.gz"):][:10]
        if any(r["observed_at"][:10] != day for r in rows):
            problems.append("%s holds a row of another day" % path)
        problems += ["%s, revision_id %s: the fields are not the manifest's" % (path, r.get("revision_id"))
                     for r in rows if list(r) != manifest["revision_fields"]]
        events += rows
    # The first and last day come from the rows, not from what the manifest says.
    first, last = (date(*map(int, events[n]["observed_at"][:10].split("-"))) for n in (0, -1))
    have = {p[-len("2026-01-01.jsonl.gz"):][:10] for p in days}
    problems += ["no file for %s" % d for d in (str(first + timedelta(n)) for n in range((last - first).days + 1)) if d not in have]
    report.check("Every day has its file, with its own rows only", problems, "%d days" % len(days))

    covered = {
        "first_day": str(first),
        "last_day": str(last),
        "first_observed_at": events[0]["observed_at"],
        "last_observed_at": events[-1]["observed_at"],
        "until_exclusive": midnight(last + timedelta(1)),
    }
    report.check("The manifest's coverage is that of the rows", ["%s: the rows give %s, the manifest says %s" % (k, v, cover.get(k))
                 for k, v in covered.items() if cover.get(k) != v], "%s to %s" % (first, last))

    head, flat, problems = read_csv(at("revisions.csv"), manifest["revision_fields"])
    problems += table_differences(head, events, flat, "revision_id")
    report.check("revisions.csv says the same as the daily files", problems, "%d events" % len(events))

    ids = Counter(r["revision_id"] for r in events)
    problems = ["revision_id %s is there %d times" % (i, n) for i, n in ids.items() if n > 1]
    order = [(when(r["observed_at"]), r["revision_id"]) for r in events]
    problems += ["revision_id %s is out of order" % b[1] for a, b in zip(order, order[1:]) if b < a]
    report.check("Every event is there once, in order", problems)

    problems = []
    for r in events:
        for field in ("observed_at", "active_period_start", "active_period_end"):
            if r[field] and int(r[field][-6:-3]) != toronto_offset(when(r[field])):
                problems.append("revision_id %s: %s %s" % (r["revision_id"], field, r[field]))
    report.check("Every time carries Toronto's offset for that date", problems)

    problems = []
    for r in events:
        words = r["header_text"] is not None
        if r["event"] not in ("revision",) + ENDS:
            problems.append("revision_id %s: event %s" % (r["revision_id"], r["event"]))
        elif words != (r["event"] == "revision"):
            problems.append("revision_id %s: a %s row %s text" % (r["revision_id"], r["event"], "with" if words else "without"))
    report.check("Every alert text is on a revision row, and only there", problems)

    problems = []
    for r in events:
        m = re.match(r"ttc-(alert|scheduled|elev)-", r["alert_id"])
        own = re.match(r"ttc-(?:alert|scheduled)-[^-]*-[a-z0-9]*-(\d+(?:-\d+)*)$", r["alert_id"])
        if not m or m.group(1) != r["alert_kind"]:
            problems.append("revision_id %s: alert_kind %s" % (r["revision_id"], r["alert_kind"]))
        elif (own.group(1) if own else None) != r["ttc_id"]:
            problems.append("revision_id %s: ttc_id %s, its alert_id ends in %s" % (r["revision_id"], r["ttc_id"], own and own.group(1)))
    report.check("Every ttc_id is the whole TTC id in its alert_id", problems)
    if problems and schema < 3:
        print("        Known in every release before 1.4.1, which corrected it (KNOWN_ISSUES.md, issue 15).")

    ended = Counter(r["observed_at"] for r in events if r["event"] == "deactivated")
    flagged = {r["observed_at"] for r in events if r["mass_deactivation"]}
    problems = ["%d alerts ended at %s, not marked as a feed outage" % (n, t) for t, n in ended.items() if n >= FEED_OUTAGE_MIN and t not in flagged]
    problems += ["revision_id %s is marked, others of the same moment are not" % r["revision_id"]
                 for r in events if r["event"] == "deactivated" and r["observed_at"] in flagged and not r["mass_deactivation"]]
    report.check("Every moment that ended %d alerts or more is marked as a feed outage" % FEED_OUTAGE_MIN, problems, "%d moments" % len(flagged))

    # The summaries, worked out again from the event rows
    by_alert = defaultdict(list)
    for r in events:
        by_alert[r["alert_id"]].append(r)
    alerts = read_jsonl_gz(at("alerts.jsonl.gz"))
    head, flat, problems = read_csv(at("alerts.csv"), manifest["alert_fields"])
    problems += ["alert_id %s: the fields are not the manifest's" % a.get("alert_id") for a in alerts if list(a) != manifest["alert_fields"]]
    problems += table_differences(head, alerts, flat, "alert_id")
    report.check("alerts.csv says the same as alerts.jsonl.gz", problems, "%d alert records" % len(alerts))

    no_end = {a["alert_id"] for a in alerts if a["status_at_snapshot"] == "end_not_recorded"}
    again = [summarize(rows) for rows in by_alert.values()]
    for a in again:
        # Only rideTO's live table could say that an alert had left unseen.
        if a["status_at_snapshot"] == "active" and a["alert_id"] in no_end:
            a["status_at_snapshot"] = "end_not_recorded"
    again.sort(key=lambda a: (when(a["first_observed_at"]), a["alert_id"]))
    report.check("Every alert summary follows from its event rows", table_differences(head, again, alerts, "alert_id"))

    found = None
    if "outages.csv" in listed:
        head, flat, problems = read_csv(at("outages.csv"), manifest["outage_fields"])
        found = outages(by_alert, no_end)
        problems += table_differences(head, found, flat, "outage_id")
        report.check("Every elevator and escalator outage follows from its event rows", problems, "%d outages" % len(found))
    else:
        report.skip("This release has no outages.csv (it came with 1.5.0)")

    fixed = None
    if "corrections.csv" in listed:
        head, fixed, problems = read_csv(at("corrections.csv"), manifest["correction_fields"])
        by_id = {str(r["revision_id"]): r for r in events}
        problems += ["revision_id %s is corrected %d times" % (i, n) for i, n in Counter(c["revision_id"] for c in fixed).items() if n > 1]
        for c in fixed:
            r = by_id.get(c["revision_id"])
            if not r:
                problems.append("revision_id %s is not in the archive" % c["revision_id"])
                continue
            bad = [f for f in ("alert_id", "ttc_id", "observed_at", "affected_routes") if c[f] != as_cell(r[f])]
            bad += [f for f in ("alert_kind", "effect", "categories") if c["published_" + f] != as_cell(r[f])]
            if bad:
                problems.append("revision_id %s: %s" % (c["revision_id"], ", ".join(bad)))
            elif all(c["published_" + f] == c["reviewed_" + f] for f in ("alert_kind", "effect", "categories")):
                problems.append("revision_id %s: nothing is corrected" % c["revision_id"])
            elif c["reviewed_alert_kind"] not in ("alert", "scheduled") or not c["reason"]:
                problems.append("revision_id %s: reviewed as %r, reason %r" % (c["revision_id"], c["reviewed_alert_kind"], c["reason"]))
        report.check("Every correction points at one published row and quotes it", problems, "%d corrections" % len(fixed))
    else:
        report.skip("This release has no corrections.csv (it came with 1.4.1)")

    rows = {"revisions.csv": len(events), "alerts.csv": len(alerts), "alerts.jsonl.gz": len(alerts)}
    if found is not None:
        rows["outages.csv"] = len(found)
    if fixed is not None:
        rows["corrections.csv"] = len(fixed)
    problems = ["%s has %d rows, the manifest says %s" % (p, n, listed[p]["rows"]) for p, n in rows.items() if listed[p]["rows"] != n]
    problems += ["%s has a row count, and it is not a table" % p for p, f in listed.items()
                 if p not in rows and not p.startswith("revisions/") and f["rows"] is not None]
    report.check("Every table has the number of rows the manifest gives", problems, "%d tables" % len(rows))

    kinds, states = Counter(r["event"] for r in events), Counter(a["status_at_snapshot"] for a in alerts)
    counted = {
        "revisions_published": len(events),
        "revision_events": kinds["revision"],
        "back_in_service_events": kinds["back_in_service"],
        "deactivation_events": kinds["deactivated"],
        "repeats_folded_published": sum(r["repeats_folded"] for r in events),
        "mass_deactivation_rows": sum(r["mass_deactivation"] for r in events),
        "max_revision_id": max(ids),
        "days": len(days),
        "alerts": len(alerts),
        "alerts_active_at_snapshot": states["active"],
        "alerts_end_not_recorded": states["end_not_recorded"],
    }
    if "repeats_folded_published" not in stats and "repeats_folded" in stats:
        del counted["repeats_folded_published"]
        report.skip("The count of folded repeats is not checked: before 1.1.1 it also counted rows the release leaves out")
    if found is not None:
        counted["outages"] = len(found)
    if fixed is not None:
        counted["corrections"] = len(fixed)
    problems = ["%s: counted %s, the manifest says %s" % (k, n, stats.get(k)) for k, n in counted.items() if stats.get(k) != n]
    report.check("The manifest's own counts are right", problems, "%d counts" % len(counted))

    total = report.passed + report.failed
    print("\n%s" % ("All %d checks passed." % total if not report.failed else "%d of %d checks failed." % (report.failed, total)))
    return 1 if report.failed else 0


if __name__ == "__main__":
    where = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    if where in ("-h", "--help") or not os.path.exists(os.path.join(where, "manifest.json")):
        print(__doc__ if where in ("-h", "--help") else "%s has no manifest.json: give the folder of a release." % where)
        sys.exit(0 if where in ("-h", "--help") else 2)
    try:
        sys.exit(verify(where))
    except (OSError, EOFError, zlib.error, ValueError, LookupError, TypeError) as error:
        print("\nFAIL  Stopped: a file cannot be read as it should be. %s: %s" % (type(error).__name__, error))
        sys.exit(1)
