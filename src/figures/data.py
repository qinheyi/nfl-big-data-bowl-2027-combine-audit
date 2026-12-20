"""Reading a Combine file set for the figures.

The figures read the official Combine CSVs.  Two layouts are supported:

``official``  the layout of the competition data page: one ``combine_tracking.csv``
              with one row per 10 Hz tracking sample, ``combine_results.csv``
              with the position class of every athlete and ``players.csv``
              with the draft year of every athlete.

``structural``  the layout of the stand-in of ``fixtures/``: one row per
              *attempt*, with the duration of the attempt in a column.  The
              stand-in exists to exercise the scripts without the competition
              files, and its rows are not frames.

A file set of the second layout is converted into the layout of the first one
before anything else reads it: the duration of an attempt is turned back into
the frame series it stands for, at the 10 Hz rate of the official file.  The
conversion is a format bridge only — it changes no rule, no threshold and no
statistic, and the statistics themselves are always computed by the frozen
Layer A modules.

Only the standard library is used.
"""

import csv
import datetime
import os

# The modules of the project are imported by the caller, which puts ``src`` on
# the path; this module needs none of them, so it imports nothing but the
# standard library.

#: The columns of the official tracking file that the Layer A features read.
OFFICIAL_TRACKING_COLUMNS = (
    "draft_year", "event_id", "nfl_id", "entity_type", "time", "drill_type",
    "drill_name", "attempt", "x", "y", "s", "a", "dis", "dir",
)

#: The columns of the official results file that the Layer A features read.
OFFICIAL_RESULTS_COLUMNS = ("draft_year", "nfl_id", "combine_position")

#: The columns of the official players file that the Layer A features read.
OFFICIAL_PLAYERS_COLUMNS = ("nfl_id", "display_name", "draft_year", "nfl_position")

#: The sampling rate of the official tracking file, in seconds per frame.
FRAME_SECONDS = 0.1

#: The names of the three files a Combine file set holds.
TRACKING_NAME = "combine_tracking.csv"
RESULTS_NAME = "combine_results.csv"
PLAYERS_NAME = "players.csv"


def _header(path):
    """The column names of a CSV file."""
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for row in reader:
            return [column.strip() for column in row]
    return []


def _rows(path):
    """The rows of a CSV file as dictionaries."""
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            yield row


def find_files(data_dir):
    """The three Combine files of a folder, by exact name and then by prefix."""
    found = {}
    if not data_dir or not os.path.isdir(data_dir):
        return found
    names = sorted(os.listdir(data_dir))
    for wanted, prefixes in (
        (TRACKING_NAME, ("combine_tracking",)),
        (RESULTS_NAME, ("combine_results",)),
        (PLAYERS_NAME, ("players",)),
    ):
        if wanted in names:
            found[wanted] = os.path.join(data_dir, wanted)
            continue
        for name in names:
            if name.lower().endswith(".csv") and name.startswith(prefixes):
                found[wanted] = os.path.join(data_dir, name)
                break
    return found


def detect_schema(files):
    """The layout of a file set: ``official``, ``structural`` or ``unknown``."""
    tracking = files.get(TRACKING_NAME)
    if not tracking or not os.path.exists(tracking):
        return "unknown"
    header = set(_header(tracking))
    if {"nfl_id", "drill_name", "attempt", "time"} <= header:
        return "official"
    if {"player_id", "drill", "attempt_number"} <= header:
        return "structural"
    return "unknown"


def _iso(moment):
    """A timestamp in the format of the official tracking file."""
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + "%03d" % (moment.microsecond // 1000)


def _convert_tracking(source, target):
    """Turn the attempt rows of the stand-in into the frame rows of the file.

    The stand-in holds one row per attempt with the duration of the attempt in
    a column.  The official file holds the frames of the attempt at 10 Hz, and
    the duration of an attempt is the span of its frames.  The frames are
    therefore rebuilt from the duration, which quantises it to the resolution
    of the official file (0.1 s).  A stand-in number is not a competition
    number and the quantisation is of no consequence for it.
    """
    rows = []
    for row in _rows(source):
        duration = row.get("duration_seconds")
        stamp = row.get("datetime")
        if not duration or not stamp:
            continue
        try:
            length = float(duration)
            start = datetime.datetime.strptime(stamp.strip(), "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if length <= 0:
            continue
        drill = (row.get("drill") or "").strip()
        athlete = (row.get("player_id") or "").strip()
        attempt = (row.get("attempt_number") or "1").strip()
        year = (row.get("draft_year") or "").strip()
        event_id = "evt_%s_%s_%s_%s" % (drill, year, athlete, attempt)
        frames = max(2, int(round(length / FRAME_SECONDS)) + 1)
        for index in range(frames):
            moment = start + datetime.timedelta(seconds=FRAME_SECONDS * index)
            rows.append(
                [
                    year,
                    event_id,
                    athlete,
                    "PLAYER",
                    _iso(moment),
                    drill,
                    drill,
                    attempt,
                    row.get("x_start") or "0.0",
                    row.get("y_start") or "0.0",
                    "0.0", "0.0", "0.0", "0.0",
                ]
            )
    _write(target, OFFICIAL_TRACKING_COLUMNS, rows)
    return target


def _convert_results(source, target):
    """The results of the stand-in carry the position class under ``position``."""
    rows = []
    for row in _rows(source):
        rows.append(
            [
                row.get("draft_year") or "",
                (row.get("player_id") or "").strip(),
                (row.get("position") or "").strip(),
                row.get("college") or "",
                row.get("height") or "",
                row.get("weight") or "",
            ]
        )
    _write(target, OFFICIAL_RESULTS_COLUMNS, rows)
    return target


def _convert_players(source, target):
    """The players of the stand-in carry the athlete under ``player_id``."""
    rows = []
    for row in _rows(source):
        rows.append(
            [
                (row.get("player_id") or "").strip(),
                (row.get("player_name") or "").strip(),
                (row.get("draft_year") or "").strip(),
                (row.get("position") or "").strip(),
            ]
        )
    _write(target, OFFICIAL_PLAYERS_COLUMNS, rows)
    return target


def _write(path, header, rows):
    """Write a CSV file."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def materialise(files, target_dir):
    """The paths of the three files to read.

    A file set in the official layout is read where it is.  A file set in the
    layout of the stand-in is converted into a temporary folder and the
    converted files are read.  The returned dictionary also carries the
    ``schema`` that was found and the folder the conversion wrote to.
    """
    schema = detect_schema(files)
    if schema == "official":
        return {
            "schema": schema,
            "directory": None,
            TRACKING_NAME: files[TRACKING_NAME],
            RESULTS_NAME: files[RESULTS_NAME],
            PLAYERS_NAME: files[PLAYERS_NAME],
        }
    if schema != "structural":
        return {"schema": schema, "directory": None}
    if not os.path.isdir(target_dir):
        os.makedirs(target_dir)
    return {
        "schema": schema,
        "directory": target_dir,
        TRACKING_NAME: _convert_tracking(
            files[TRACKING_NAME], os.path.join(target_dir, TRACKING_NAME)
        ),
        RESULTS_NAME: _convert_results(
            files[RESULTS_NAME], os.path.join(target_dir, RESULTS_NAME)
        ),
        PLAYERS_NAME: _convert_players(
            files[PLAYERS_NAME], os.path.join(target_dir, PLAYERS_NAME)
        ),
    }
