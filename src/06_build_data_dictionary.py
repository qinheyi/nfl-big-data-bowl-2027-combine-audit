#!/usr/bin/env python3
"""Build the data dictionary: one row per field, with its unit, nullability and traps.

    python3 scripts/06_build_data_dictionary.py

Output: reports/data_dictionary.md

The dictionary is generated from the files themselves, so it cannot describe a
schema the data does not have. The traps column mixes two things: notes that are
known for this competition, and notes detected in the data (a column that is
constant, a column that is unique per row, a column that is empty).
"""

import argparse
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    data_files, fixture_warning, log, resolve_data_dir, table, write_report,
)

# Traps that are known for this competition and that the data cannot show on its own.
KNOWN_TRAPS = {
    "time_40_yard_dash": "Official stopwatch value: the athlete's BEST attempt, not one attempt "
                         "in the tracking file. See check 1.",
    "time_60_yard_shuttle": "Official stopwatch value, best attempt. See check 1.",
    "time_3_cone_drill": "Official stopwatch value, best attempt. See check 1.",
    "time_20_yard_shuttle": "Official stopwatch value, best attempt. See check 1.",
    "time_bench_press": "Official stopwatch value, best attempt. See check 1.",
    "time_broad_jump": "Official stopwatch value, best attempt. See check 1.",
    "time_vertical_jump": "Official stopwatch value, best attempt. See check 1.",
    "datetime": "Frame timestamp. The span of the frames of one attempt is the attempt "
                "duration; it is not the official time.",
    "ax": "Acceleration magnitude, never negative (host post 761103). The sign is not a direction.",
    "ay": "Acceleration magnitude, never negative (host post 761103).",
    "az": "Acceleration magnitude, never negative (host post 761103).",
    "vx": "Velocity component in the frame's coordinate system; sign depends on the heading.",
    "vy": "Velocity component in the frame's coordinate system; sign depends on the heading.",
    "x": "Position in the tracking coordinate system of that file; not the field coordinate system.",
    "y": "Position in the tracking coordinate system of that file; not the field coordinate system.",
    "z": "Position in the tracking coordinate system of that file.",
    "game_id": "Join key to games.csv and the game tracking files.",
    "play_id": "Join key to the play level tables. In the combine tracking files it identifies "
               "an attempt.",
    "player_id": "The join key across every table. Names are not keys: see check 3.",
    "player_name": "Free text. The same player can be spelled differently in different files.",
    "nfl_id": "The player identifier used in the combine and game tracking files.",
    "week": "Game week. Only meaningful for the game tracking files.",
    "team": "Team name or abbreviation, see check 3 for how the game tables differ.",
    "home_team": "Team name or abbreviation, see check 3.",
    "away_team": "Team name or abbreviation, see check 3.",
    "opponent": "Team name or abbreviation, see check 3.",
    "college": "College name as written by the data owner; the spelling varies.",
    "country": "College country, mostly for players who did not play in the NCAA.",
    "position": "Position code; some files use a longer form than others.",
    "player_height": "Height, inches in the combine files. Confirm the unit before using it.",
    "player_weight": "Weight, pounds in the combine files. Confirm the unit before using it.",
    "height": "Height. Confirm the unit before using it.",
    "weight": "Weight. Confirm the unit before using it.",
}

# The first hint that matches wins, so the specific ones come first.
UNIT_HINTS = [
    ("_kg", "kg"), ("kg", "kg"), ("_cm", "cm"),
    ("time", "s"), ("_sec", "s"), ("seconds", "s"),
    ("accel", "units/frame^2"),
    ("speed", "units/frame"), ("velocity", "units/frame"),
    ("weight", "lbs"), ("height", "in"), ("age", "years"),
    ("dist", "yd"), ("speed_", "mph"),
    ("play_id", "id"), ("game_id", "id"), ("player_id", "id"), ("nfl_id", "id"),
    ("frame_id", "count"), ("week", "week"),
    ("_date", "date"), ("datetime", "timestamp"),
]


def guess_unit(name):
    lowered = name.lower()
    for hint, unit in UNIT_HINTS:
        if hint in lowered:
            return unit
    return ""


def load_profiler():
    """The profiler in 02_profile.py, loaded by path because of its file name."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_profile.py")
    spec = importlib.util.spec_from_file_location("profile_module", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.profile_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--sample-rows", type=int, default=50000)
    parser.add_argument("--report", default="data_dictionary.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run scripts/01_download.py first.")
        return 2
    files = data_files(data_dir)
    profile_file = load_profiler()

    lines = ["# Data dictionary — NFL Big Data Bowl 2027", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "One row per field. The type, the missing rate and the notes are read from the files, "
        "not from a description. The unit column is a guess from the field name and has to be "
        "confirmed against the competition data page before it is used in a write up.",
        "",
    ]

    for name, path in sorted(files.items()):
        log(f"profiling {name}")
        profile = profile_file(path, args.sample_rows)
        lines += [f"## `{name}`", "",
                  f"Rows: {profile['rows']:,} ({profile['count_kind']}). "
                  f"Profiled sample: {profile['sampled']:,} rows.", ""]
        rows = []
        for column in profile["columns"]:
            notes = []
            if column["name"] in KNOWN_TRAPS:
                notes.append(KNOWN_TRAPS[column["name"]])
            if column["missing_rate"] >= 1.0:
                notes.append("EMPTY in this file")
            elif column["missing_rate"] > 0:
                notes.append(f"{column['missing_rate']:.1%} of the sampled rows are empty")
            if column["distinct"] == 1 and column["present"]:
                notes.append("constant value")
            if column["distinct"] != "20000+" and column["missing_rate"] == 0 \
                    and column["present"] >= column["distinct"] and profile["sampled"] > 0 \
                    and column["distinct"] == profile["sampled"]:
                notes.append("unique per row, a key candidate")
            rows.append([
                column["name"], column["type"], guess_unit(column["name"]),
                "no" if column["missing_rate"] == 0 else f"{column['missing_rate']:.1%}",
                column["distinct"], "; ".join(notes),
            ])
        lines += table(["field", "type", "unit (guess)", "nullable", "distinct", "notes"], rows)
        lines.append("")

    lines += ["## Known traps that apply to the whole competition", "",
              "- The official stopwatch values are best attempts and cannot be aligned to one "
              "tracking attempt (host post 751371). Check 1 measures the gap.",
              "- The 2024 defensive back drill pull is truncated: its tracking median is about "
              "5.9 s against 11.5 s in 2023 and 10.0 s in 2025 (host post 757318). Check 2 "
              "prints the gate a drill has to pass before a cross year comparison.",
              "- `game_tracking` holds only the selected players of the 23-25 seasons, and the "
              "career success table holds regular season games only (host post 752544).",
              "- Acceleration is a magnitude and never negative (host post 761103).",
              "- The tracking coordinate system is the file's own, not the field's.",
              "- Names are not keys. Use the id, and read check 3 for where that rule breaks.",
              "",
              ]
    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
