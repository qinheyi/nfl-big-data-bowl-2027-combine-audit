#!/usr/bin/env python3
"""Builders of the real-data-derived test sets used by the verdict audit.

WHAT THIS IS
------------
The cases of `verdict_cases.py` need Combine files to run the frozen pipeline
over.  Mocking the data layer is not allowed, so every case is built on the
**real** files of `nfl/data/raw/`:

* the athlete identities, the draft years and the position classes come from
  the real `players.csv` and `combine_results.csv` (copied verbatim);
* the drill names are real drill names of the delivered file;
* the attempt durations are the **real measured durations** of the real
  attempts of the real athletes.

WHAT IS SYNTHETIC
------------------
The tracking *rows* of the built files are synthetic: the code under audit
needs one row per 10 Hz frame, so the real duration of a real attempt is
re-emitted as a run of frames that starts at a synthetic timestamp and has the
real duration.

So: **the durations are real measurements of real athletes; the frame rows
that carry them are synthetic.**  The `exchangeable` base re-assigns the real
measured durations of the 2023 cohort of a class to the 2024 and 2025 cohorts
of the same class, in nfl_id order, so that the three years are exchangeable
by construction; that re-assignment is a synthetic pairing and is labelled as
such in the `PROVENANCE.json` of every built file.

The competition data is CC BY-NC 4.0.  Everything this module writes stays
under `nfl/audits/` and is never published.
"""

import csv
import datetime
import json
import os
import zlib

NFL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(NFL_DIR, "data", "raw")
AUDIT_DIR = os.path.join(NFL_DIR, "audits")
CACHE = os.path.join(AUDIT_DIR, "_real_attempts.json")

YEARS = ("2023", "2024", "2025")
FRAME_PERIOD = 0.1  # the delivered file is sampled at 10 Hz
MAX_ATHLETES_PER_CLASS = 40

TRACKING_HEADER = [
    "draft_year", "event_id", "nfl_id", "entity_type", "time", "drill_type",
    "drill_name", "attempt", "x", "y", "s", "a", "dis", "dir",
]


def _parse_time(text):
    """The `time` column of the delivered file, in seconds since the epoch."""
    moment = datetime.datetime.strptime(text[:19], "%Y-%m-%dT%H:%M:%S")
    if len(text) > 20:
        return moment.timestamp() + float(text[20:23]) / 1000.0
    return moment.timestamp()


def load_real_attempts(drills):
    """The real attempt durations of the real attempts of the real athletes.

    Returns ``{"<drill>|<year>|<class>": {nfl_id: [duration, ...]}}`` and the
    set of position classes that the drill draws on in any year.
    """
    if os.path.isfile(CACHE):
        with open(CACHE, encoding="utf-8") as handle:
            blob = json.load(handle)
        if set(drills).issubset(set(blob["classes"])):
            return blob["attempts"], blob["classes"]

    position = {}
    for row in csv.DictReader(open(os.path.join(RAW_DIR, "combine_results.csv"), encoding="utf-8")):
        position[row["nfl_id"]] = (row["draft_year"], row["combine_position"])

    spans = {}
    with open(os.path.join(RAW_DIR, "combine_tracking.csv"), encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            drill = row["drill_name"]
            if drill not in drills:
                continue
            key = (row["event_id"], row["nfl_id"], drill, row["attempt"])
            holder = position.get(row["nfl_id"])
            if holder is None or row["entity_type"] == "BALL":
                continue
            # every frame of the attempt contributes a timestamp: the duration is
            # the span of the frames (D3), so the rows must not be de-duplicated
            spans.setdefault(key, []).append(_parse_time(row["time"]))

    attempts = {}
    classes = {}
    for (event_id, nfl_id, drill, attempt), stamps in spans.items():
        year, position_class = position[nfl_id]
        cell = (drill, year, position_class)
        classes.setdefault(drill, set()).add(position_class)
        attempts.setdefault(cell, {}).setdefault(nfl_id, []).append(max(stamps) - min(stamps))

    blob = {
        "attempts": {"%s|%s|%s" % key: value for key, value in attempts.items()},
        "classes": {drill: sorted(value) for drill, value in classes.items()},
    }
    with open(CACHE, "w", encoding="utf-8") as handle:
        json.dump(blob, handle, indent=1, sort_keys=True)
    return blob["attempts"], blob["classes"]


def real_durations(drills):
    """``{(drill, year, class): {nfl_id: [durations]}}`` and the class sets."""
    blob, classes = load_real_attempts(drills)
    attempts = {}
    for key, value in blob.items():
        drill, year, position_class = key.split("|")
        attempts[(drill, year, position_class)] = value
    return attempts, classes


def roster_by_class():
    """The real roster of every year, by position class, from the real files."""
    position = {}
    for row in csv.DictReader(open(os.path.join(RAW_DIR, "combine_results.csv"), encoding="utf-8")):
        position[row["nfl_id"]] = (row["draft_year"], row["combine_position"])
    roster = {}
    for year in YEARS:
        for nfl_id, (athlete_year, position_class) in position.items():
            if athlete_year != year:
                continue
            roster.setdefault(position_class, {}).setdefault(year, []).append(nfl_id)
    for position_class in roster:
        for year in roster[position_class]:
            roster[position_class][year].sort()
    return roster


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def _split(instruction):
    """``"exchangeable+truncate:50%"`` -> ``("exchangeable", "truncate:50%")``."""
    parts = instruction.split("+")
    base = parts[0]
    modifier = parts[1] if len(parts) > 1 else None
    return base, modifier


def build_dataset(directory, drills, plan):
    """Write a Combine file set for one scenario.

    `plan` maps a drill name to a per year instruction:

        {"GAUNTLET_DRILL": {"2023": "exchangeable",
                            "2024": "exchangeable+truncate:50%",
                            "2025": "exchangeable"}}

    Bases:

    ``as_is``          the real athletes of the year who really took the drill,
                       with their real measured durations.
    ``exchangeable``   the same number of athletes of every year of the class,
                       all three years carrying the **same** real duration
                       multiset, so the three years are exchangeable by
                       construction and the drill is known comparable.

    Modifiers:

    ``shift:40%``      every duration of the year is multiplied by 1.40.
    ``truncate:50%``   every duration of the year is multiplied by 0.50.
    ``addsd:0.35``     every duration of the year is moved up by 0.35 times the
                       pooled standard deviation of the class, so the class mean
                       shift of the year is 0.35 pooled standard deviations by
                       construction.
    ``drop:40%``       only the first 40% of the athletes of the year take part.
    ``longtail``       one athlete of the year takes one very long attempt, so
                       the upper tail of the year is long rather than cut.  The
                       athlete metric of that athlete does not move: it is the
                       median of three attempts.

    The frame rows are synthetic: a real duration is re-emitted as a run of
    10 Hz frames that starts at a synthetic timestamp.
    """
    os.makedirs(directory, exist_ok=True)
    attempts, classes = real_durations(drills)
    roster = roster_by_class()
    drill_classes = {drill: set(value) for drill, value in classes.items()}

    tracking = []
    provenance = {}
    for drill in sorted(drills):
        for position_class in sorted(drill_classes[drill]):
            # the reference multiset of the class: the real measured durations
            # of the 2023 cohort of the class, sorted
            reference = []
            for values in attempts.get((drill, "2023", position_class), {}).values():
                reference.extend(values)
            reference.sort()
            # the same number of athletes in every year of the class, so that the
            # three years carry the very same multiset of athlete metrics
            class_size = min(
                [len(roster.get(position_class, {}).get(year, [])) for year in YEARS]
                + [len(reference) // 2, MAX_ATHLETES_PER_CLASS]
            )
            n_exchangeable = max(0, class_size)
            # the athlete level metric of the reference multiset, and its
            # standard deviation: the `addsd` modifier is expressed in these
            # units, so the class mean shift of the year is known by
            # construction
            metrics = [
                (reference[2 * index] + reference[2 * index + 1]) / 2.0
                for index in range(n_exchangeable)
            ]
            class_sd = 0.0
            if len(metrics) > 1:
                average = sum(metrics) / len(metrics)
                class_sd = (
                    sum((value - average) ** 2 for value in metrics) / float(len(metrics) - 1)
                ) ** 0.5
            for year in YEARS:
                instruction = plan.get(drill, {}).get(year, "as_is")
                base, modifier = _split(instruction)
                real = attempts.get((drill, year, position_class), {})
                athletes = list(roster.get(position_class, {}).get(year, []))
                if not athletes:
                    continue

                if base == "as_is":
                    # only the athletes who really took the drill in that year
                    athletes = [nfl_id for nfl_id in athletes if real.get(nfl_id)]
                    durations = {}
                    for nfl_id in athletes:
                        durations[nfl_id] = list(real[nfl_id])
                else:
                    athletes = athletes[:n_exchangeable]
                    durations = {}
                    for index, nfl_id in enumerate(athletes):
                        # two attempts out of the shared reference multiset, so
                        # the median of the athlete is the same in every year
                        durations[nfl_id] = [
                            reference[2 * index],
                            reference[2 * index + 1],
                        ]

                if modifier and modifier.startswith("drop:"):
                    share = float(modifier.split(":")[1].rstrip("%")) / 100.0
                    keep = max(1, int(round(len(athletes) * share)))
                    athletes = athletes[:keep]
                    durations = {nfl_id: durations[nfl_id] for nfl_id in athletes}

                for index, nfl_id in enumerate(athletes):
                    values = list(durations[nfl_id])
                    if modifier and modifier.startswith("shift:"):
                        factor = 1.0 + float(modifier.split(":")[1].rstrip("%")) / 100.0
                        values = [value * factor for value in values]
                    elif modifier and modifier.startswith("truncate:"):
                        factor = float(modifier.split(":")[1].rstrip("%")) / 100.0
                        values = [value * factor for value in values]
                    elif modifier and modifier.startswith("addsd:"):
                        offset = float(modifier.split(":")[1]) * class_sd
                        values = [value + offset for value in values]
                    elif modifier == "longtail" and index == 0:
                        # one long attempt, so the athlete takes three attempts
                        # and its median does not move
                        values = values + [max(values) * 4.0]
                    for attempt_index, value in enumerate(values):
                        start = datetime.datetime(int(year), 3, 1, 10, 0, 0)
                        # a deterministic offset, so two runs build the same file
                        offset = zlib.crc32(("%s|%s" % (drill, nfl_id)).encode("utf-8")) % 3600
                        start = start + datetime.timedelta(seconds=offset)
                        n_frames = max(2, int(round(value / FRAME_PERIOD)))
                        for step in range(n_frames):
                            # the frames are spread over the real duration, so
                            # the span of the attempt is the real duration
                            moment = start + datetime.timedelta(
                                seconds=value * step / float(n_frames - 1)
                            )
                            tracking.append([
                                year, "evt_%s_%s" % (year, drill), nfl_id, "PLAYER",
                                moment.strftime("%Y-%m-%dT%H:%M:%S.")
                                + "%03d" % (moment.microsecond // 1000),
                                "TYPE", drill, attempt_index + 1,
                                "1.0", "2.0", "3.0", "4.0", "5.0", "6.0",
                            ])
                provenance["%s|%s|%s" % (drill, year, position_class)] = instruction

    # the real cohort files, copied verbatim so that the denominators of the
    # coverage rule are the real ones
    for name in ("players.csv", "combine_results.csv"):
        with open(os.path.join(RAW_DIR, name), encoding="utf-8") as handle:
            content = handle.read()
        with open(os.path.join(directory, name), "w", encoding="utf-8") as handle:
            handle.write(content)

    write_csv(os.path.join(directory, "combine_tracking.csv"), TRACKING_HEADER, tracking)
    with open(os.path.join(directory, "PROVENANCE.json"), "w", encoding="utf-8") as handle:
        json.dump(
            {
                "note": (
                    "SYNTHETIC frame rows over REAL athlete identities, REAL drill names "
                    "and REAL measured attempt durations. Built by nfl/audits/realcase.py "
                    "for the verdict audit only. Never published."
                ),
                "drills": sorted(drills),
                "plan": plan,
                "per_cell_instruction": provenance,
            },
            handle,
            indent=1,
            sort_keys=True,
        )
    return directory
