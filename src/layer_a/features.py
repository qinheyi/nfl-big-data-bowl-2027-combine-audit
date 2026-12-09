"""Attempt level and athlete level features built from the official Combine CSVs.

The definitions implemented here come from the frozen Layer A plan:

D1  cell             one ``(drill_name, draft_year)`` pair
D2  attempt          one distinct ``(event_id, nfl_id, drill_name, attempt)`` row group
D3  attempt duration ``max(time) - min(time)`` with the timestamps parsed to numbers first
D4  ball frames      a BALL row belongs to the attempt of the player that carries it
D5  athlete metric   ``m(a, d, y)`` = median of the athlete's attempt durations in the cell
D6  counts           n_attempts, n_athletes, attempts_per_athlete, n_positions
D7  position class   ``combine_position`` from ``combine_results.csv``
D8  coverage         participants of the year over the eligible players of that year

Only the Python standard library is used.
"""

import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from nfl_common import iter_rows, parse_time_seconds

from . import stats

#: The three draft years of the Combine files.
YEARS = ("2023", "2024", "2025")

#: The four fields that identify one attempt (D2).
ATTEMPT_KEY_FIELDS = ("event_id", "nfl_id", "drill_name", "attempt")

#: Entity type of a ball row (D4).
BALL_ENTITY = "BALL"


def attempt_key(row, include_event=True):
    """Identity of one drill attempt (D2).

    The event id is part of the identity: the same athlete, drill and attempt
    number can appear under two events, and dropping the event merges them.
    """
    parts = [row.get("nfl_id"), row.get("drill_name"), row.get("attempt")]
    if include_event:
        parts = [row.get("event_id")] + parts
    return tuple(parts)


def _span(timestamps):
    """``max - min`` of a list of parsed timestamps (D3)."""
    if not timestamps:
        return None
    return max(timestamps) - min(timestamps)


def load_attempts(tracking_path, include_event=True):
    """Read the Combine tracking file into attempts (D2, D3, D4).

    Returns the attempts keyed by :func:`attempt_key` and a dictionary of
    counters collected while reading.
    """
    attempts = {}
    keys_without_event = set()
    counters = {
        "rows": 0,
        "rows_without_timestamp": 0,
        "rows_without_player": 0,
        "rows_without_drill": 0,
        "ball_rows": 0,
    }
    for row in iter_rows(tracking_path):
        counters["rows"] += 1
        nfl_id = row.get("nfl_id")
        drill_name = row.get("drill_name")
        if nfl_id is None:
            counters["rows_without_player"] += 1
            continue
        if drill_name is None:
            counters["rows_without_drill"] += 1
            continue
        key = attempt_key(row, include_event)
        keys_without_event.add(attempt_key(row, False))
        entry = attempts.get(key)
        if entry is None:
            draft_year = row.get("draft_year")
            entry = {
                "event_id": row.get("event_id"),
                "nfl_id": str(nfl_id),
                "drill_name": str(drill_name),
                "attempt": row.get("attempt"),
                "draft_year": str(draft_year) if draft_year is not None else None,
                "combined_timestamps": [],
                "player_timestamps": [],
                "n_frames": 0,
                "n_ball_frames": 0,
            }
            attempts[key] = entry
        entry["n_frames"] += 1
        stamp = parse_time_seconds(row.get("time"))
        if stamp is None:
            counters["rows_without_timestamp"] += 1
            continue
        entry["combined_timestamps"].append(stamp)
        if row.get("entity_type") == BALL_ENTITY:
            entry["n_ball_frames"] += 1
            counters["ball_rows"] += 1
        else:
            entry["player_timestamps"].append(stamp)
    for entry in attempts.values():
        entry["duration_combined_s"] = _span(entry["combined_timestamps"])
        entry["duration_player_only_s"] = _span(entry["player_timestamps"])
        entry["n_player_frames"] = entry["n_frames"] - entry["n_ball_frames"]
        entry["has_ball"] = entry["n_ball_frames"] > 0
        entry.pop("combined_timestamps")
        entry.pop("player_timestamps")
    counters["attempts"] = len(attempts)
    counters["attempts_without_event"] = len(keys_without_event)
    return attempts, counters


def load_players(players_path):
    """Read ``players.csv`` into a dictionary keyed by the player id."""
    players = {}
    for row in iter_rows(players_path):
        nfl_id = row.get("nfl_id")
        if nfl_id is None:
            continue
        draft_year = row.get("draft_year")
        players[str(nfl_id)] = {
            "nfl_id": str(nfl_id),
            "draft_year": str(draft_year) if draft_year is not None else None,
            "nfl_position": row.get("nfl_position"),
            "display_name": row.get("display_name"),
        }
    return players


def load_position_classes(results_path):
    """Read the position class of every athlete (D7).

    ``combine_position`` is the position class; the finer ``nfl_position`` of
    ``players.csv`` is not used for stratification.
    """
    classes = {}
    for row in iter_rows(results_path):
        nfl_id = row.get("nfl_id")
        if nfl_id is None:
            continue
        classes[str(nfl_id)] = (row.get("combine_position") or "").strip()
    return classes


def build_cells(attempts):
    """Group the attempts into cells (D1) and athletes (D5, D6).

    Every cell holds its attempts, the athletes inside it and the athlete metric
    of each athlete.
    """
    cells = {}
    for attempt in attempts.values():
        key = (attempt["drill_name"], attempt["draft_year"])
        cell = cells.get(key)
        if cell is None:
            cell = {
                "drill_name": attempt["drill_name"],
                "draft_year": attempt["draft_year"],
                "attempts": [],
                "athletes": {},
            }
            cells[key] = cell
        cell["attempts"].append(attempt)
        athletes = cell["athletes"]
        record = athletes.get(attempt["nfl_id"])
        if record is None:
            record = {
                "nfl_id": attempt["nfl_id"],
                "attempts": [],
                "durations_player_only_s": [],
                "durations_combined_s": [],
                "m": None,
            }
            athletes[attempt["nfl_id"]] = record
        record["attempts"].append(attempt)
        if attempt["duration_player_only_s"] is not None:
            record["durations_player_only_s"].append(attempt["duration_player_only_s"])
        if attempt["duration_combined_s"] is not None:
            record["durations_combined_s"].append(attempt["duration_combined_s"])
    for cell in cells.values():
        for record in cell["athletes"].values():
            record["n_attempts"] = len(record["attempts"])
            record["m"] = stats.percentile(record["durations_player_only_s"], 0.5)
            record["has_ball"] = any(attempt["has_ball"] for attempt in record["attempts"])
    return cells


def cell_durations(cell, flavour="player_only"):
    """Attempt durations of a cell (D4).

    ``player_only`` keeps the frames of the athlete, ``combined`` keeps every row
    of the attempt, including the rows of the ball the athlete carries.
    """
    key = "duration_player_only_s" if flavour == "player_only" else "duration_combined_s"
    return [attempt[key] for attempt in cell["attempts"] if attempt[key] is not None]


def cell_summary(cell, position_class):
    """Counts and duration distribution of one cell (D6, and the D5 exception).

    The duration median and the inter quartile range are computed on attempt
    durations; every other statistic of the layer is computed on the athlete
    metric.
    """
    athletes = cell["athletes"]
    durations_player = cell_durations(cell, "player_only")
    durations_combined = cell_durations(cell, "combined")
    classes = set()
    athletes_without_class = 0
    for record in athletes.values():
        name = position_class.get(record["nfl_id"])
        if name:
            classes.add(name)
        else:
            athletes_without_class += 1
    single_attempt = sum(1 for record in athletes.values() if record["n_attempts"] == 1)
    n_attempts = len(cell["attempts"])
    n_athletes = len(athletes)
    return {
        "drill_name": cell["drill_name"],
        "draft_year": cell["draft_year"],
        "n_attempts": n_attempts,
        "n_athletes": n_athletes,
        "n_positions": len(classes),
        "position_classes": sorted(classes),
        "attempts_per_athlete": (n_attempts / float(n_athletes)) if n_athletes else None,
        "athletes_without_position_class": athletes_without_class,
        "n_attempts_with_ball": sum(1 for attempt in cell["attempts"] if attempt["has_ball"]),
        "athletes_with_single_attempt": single_attempt,
        "single_attempt_share": (single_attempt / float(n_athletes)) if n_athletes else None,
        "duration_median_s": stats.percentile(durations_player, 0.5),
        "duration_iqr_s": stats.interquartile_range(durations_player),
        "duration_p10_s": stats.percentile(durations_player, 0.10),
        "duration_p90_s": stats.percentile(durations_player, 0.90),
        "duration_p95_s": stats.percentile(durations_player, 0.95),
        "duration_min_s": min(durations_player) if durations_player else None,
        "duration_max_s": max(durations_player) if durations_player else None,
        "duration_median_s_combined": stats.percentile(durations_combined, 0.5),
        "duration_iqr_s_combined": stats.interquartile_range(durations_combined),
        "duration_p95_s_combined": stats.percentile(durations_combined, 0.95),
    }


def position_classes_by_drill(cells, position_class):
    """Position classes of every drill over all three years (D8).

    The set is a property of the drill: it is built from the participants of the
    drill in any year, so it does not change with the year and the three years
    of one drill are built on the same eligible population.
    """
    classes = {}
    for cell in cells.values():
        drill = cell["drill_name"]
        known = classes.setdefault(drill, set())
        for record in cell["athletes"].values():
            name = position_class.get(record["nfl_id"])
            if name:
                known.add(name)
    return classes


def compute_coverage(cells, players, position_class, classes_by_drill):
    """Coverage of every drill and year (D8).

    The numerator is the number of athletes of the year who did the drill. The
    denominator is the number of athletes of the same draft year whose position
    class is one of the classes the drill draws on, which is a drill level
    property. It is therefore not read from the participation of that year and
    the three years of a drill share one eligible population.
    """
    coverage = {}
    for drill in sorted(classes_by_drill):
        classes = classes_by_drill[drill]
        per_year = {}
        for year in YEARS:
            eligible = [
                player
                for player in players.values()
                if player["draft_year"] == year and position_class.get(player["nfl_id"]) in classes
            ]
            cell = cells.get((drill, year))
            participants = 0
            participants_without_class = 0
            if cell is not None:
                for record in cell["athletes"].values():
                    if position_class.get(record["nfl_id"]):
                        participants += 1
                    else:
                        participants_without_class += 1
            denominator = len(eligible)
            per_year[year] = {
                "participants": participants,
                "participants_without_position_class": participants_without_class,
                "eligible": denominator,
                "coverage": (participants / float(denominator)) if denominator else None,
                "reason": None if denominator else "no eligible athlete in this draft year",
            }
        coverage[drill] = per_year
    return coverage


def class_members(cells, drill, year, position_class):
    """Athletes of one position class inside one cell, with their metric."""
    cell = cells.get((drill, year))
    if cell is None:
        return []
    members = []
    for record in cell["athletes"].values():
        if not position_class.get(record["nfl_id"]):
            continue
        if record["m"] is None:
            continue
        members.append(
            {
                "nfl_id": record["nfl_id"],
                "m": record["m"],
                "n_attempts": record["n_attempts"],
                "durations_player_only_s": list(record["durations_player_only_s"]),
            }
        )
    members.sort(key=lambda item: item["nfl_id"])
    return members


def drill_class_table(cells, drill, position_class):
    """Position classes of one drill with their size in every year (D9)."""
    table = {}
    for (cell_drill, year), cell in cells.items():
        if cell_drill != drill:
            continue
        for record in cell["athletes"].values():
            name = position_class.get(record["nfl_id"])
            if not name:
                continue
            entry = table.setdefault(name, {year: [] for year in YEARS})
            if record["m"] is not None:
                entry[year].append(
                    {
                        "nfl_id": record["nfl_id"],
                        "m": record["m"],
                        "n_attempts": record["n_attempts"],
                        "durations_player_only_s": list(record["durations_player_only_s"]),
                    }
                )
    for name in table:
        for year in YEARS:
            table[name][year].sort(key=lambda item: item["nfl_id"])
    return table
