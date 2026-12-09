"""Shared helpers for the NFL Big Data Bowl 2027 exploration scripts.

Standard library only, on purpose: this machine has no pandas / polars / pyarrow,
and the competition files are large (about 2.2 GiB in total), so the helpers below
read CSV files in a streaming way and never load a whole file into memory.

Data licence note: the competition data is released under CC BY-NC 4.0. Derived
tables built from it must stay local; nothing under data/derived/ may be published.
"""

import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict

# --- paths -------------------------------------------------------------------

NFL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(NFL_DIR, "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
DERIVED_DIR = os.path.join(DATA_DIR, "derived")
REPORT_DIR = os.path.join(NFL_DIR, "reports")
FIXTURE_DIR = os.path.join(NFL_DIR, "fixtures")

COMPETITION = "nfl-big-data-bowl-2027"
# The official data page lists one combine_tracking.csv, and the game tracking frames
# arrive one file per season (game_tracking_2023.csv, game_tracking_2024.csv,
# game_tracking_2025.csv). The scripts therefore never rely on a file name to know the
# draft class: it comes from the data. A requirement that ends in "*" is a prefix and
# matches any file that starts with it, which also lets the fixture set use a single
# combined game_tracking.csv.
EXPECTED_FILES = [
    "players.csv",
    "combine_results.csv",
    "combine_tracking.csv",
    "games.csv",
    "player_play.csv",
    "player_career_successes.csv",
    "game_tracking*",
]
TRACKING_FILES = [name for name in EXPECTED_FILES if "tracking" in name]

# Canonical urls of every discussion post this project cites.
#
# The short form https://www.kaggle.com/general/<id> redirects, so it is never used.
# A 2027 post belongs to the 2027 competition forum; the three platform level posts
# belong to the 2026 Prediction competition forum and are cited as a precedent of how
# the platform handled a leak and a public high score, not as a rule of the 2027 round.
def _discussion(competition, post_id):
    return f"https://www.kaggle.com/competitions/{competition}/discussion/{post_id}"


POST_URLS = {
    # The five threads the host answered in, on the 2027 forum.
    "751371": _discussion("nfl-big-data-bowl-2027", 751371),
    "752669": _discussion("nfl-big-data-bowl-2027", 752669),
    "757318": _discussion("nfl-big-data-bowl-2027", 757318),
    "761103": _discussion("nfl-big-data-bowl-2027", 761103),
    "752544": _discussion("nfl-big-data-bowl-2027", 752544),
    # Platform level posts from Kaggle staff, on the 2026 Prediction forum. Historical
    # precedent, never the 2027 rules.
    "613048": _discussion("nfl-big-data-bowl-2026-prediction", 613048),
    "651508": _discussion("nfl-big-data-bowl-2026-prediction", 651508),
    "670967": _discussion("nfl-big-data-bowl-2026-prediction", 670967),
}

# The four numbers that circulate around the Combine tracking file, and what each
# one is. Only the first two are the official ones. The other two are two different
# contestants' own numbers and must never be cited as file facts — and they must
# never be merged into one source either.
NUMBER_PROVENANCE = {
    "6,310": {
        "is": "the official number of Combine drill attempts in combine_tracking.csv, from the "
              "competition data page (`across 6,310 Combine drill attempts`); one attempt is a "
              "distinct (event_id, nfl_id, drill_name, attempt) group. The file itself holds "
              "463,189 10 Hz tracking-sample rows, which is a different number and is our own "
              "measurement, not an official figure",
        "role": "the yardstick the attempt count reconciliation compares against",
    },
    "14": {
        "is": "the raw column count of combine_tracking.csv, from the competition data page",
        "role": "the yardstick the column count is compared against",
    },
    "6,301": {
        "is": "Dilip Teneti's own count of the attempts he featurised, from his discussion "
              "post 760108 (`I featurised all 6,301 tracked attempts across 510 prospects`); "
              "it is not an official row count and it is not the file count",
        "role": "must never be cited as a file fact; if it appears in our own documents it is "
                "a stale note and has to be corrected",
    },
    "24": {
        "is": "the number of feature columns nailong (Kaggle `vkmxoa`) expanded his rows into, "
              "from his public notebook log (`event features: 6310 attempts x 24 columns`); it is "
              "not the raw column count of the file",
        "role": "raw columns and expanded feature columns are two different things and must "
                "never be mixed",
    },
}

# The published figures of the competition data page. They are the yardstick for the
# row count reconciliation: a script that counts differently from the official page
# would publish numbers a judge can contradict in one click.
#
# Two different units live here and must not be mixed. "rows" is a published row
# count. "attempts" is a published count of drill attempts, which in the tracking
# file is a group of 10 Hz sample rows and not a row. The sample row count of the
# tracking file is our own measurement and is labelled as such.
OFFICIAL_REFERENCE = {
    "combine_tracking.csv": {
        "attempts": 6310,
        "columns": 14,
        "what": "drill attempts, counted as distinct (event_id, nfl_id, drill_name, attempt) groups",
        "sample_rows": 463189,
        "sample_rows_note": "our own count of the 10 Hz tracking-sample rows; the data page "
                            "publishes no frame count",
        "sample_rows_by_kind": {"PLAYER": 431094, "BALL": 32095},
        "sample_rows_by_kind_note": "our own count of the sample rows by entity_type",
    },
    "combine_results.csv": {
        "rows": 510,
        "columns": 18,
        "what": "athletes, one row per athlete",
    },
    "player_career_successes.csv": {
        "rows": 510,
        "columns": 9,
        "what": "athletes, one row per athlete",
    },
    "games.csv": {
        "rows": 1002,
        "columns": 7,
        "what": "games",
    },
    "players.csv": {
        "rows": 510,
        "columns": 10,
        "what": "athletes of the three draft classes",
    },
    "player_play.csv": {
        "rows": 316338,
        "columns": 64,
        "what": "player-play records; the data page catalog says 316,338 records, and the file "
                "distributed to the teams holds fewer rows than that",
    },
    "game_tracking_2023.csv": {
        "columns": 12,
        "what": "10 Hz game tracking samples; the page gives a size, not a row count",
    },
    "game_tracking_2024.csv": {
        "columns": 12,
        "what": "10 Hz game tracking samples; the page gives a size, not a row count",
    },
    "game_tracking_2025.csv": {
        "columns": 12,
        "what": "10 Hz game tracking samples; the page gives a size, not a row count",
    },
}

# --- competition facts that the checks below must respect -------------------------
# Source: the competition data page and the host's answers in the Kaggle forum.
# These are expectations to test, not facts to hard-code into a result.
# Every one of these five threads was started by a competitor asking a question; the
# host answered inside the thread. The wording below says which part is the host's
# reply and which part is the asker's own measurement. The durations in 757318 are
# the asker's, not the host's, and the host did not confirm them.
HOST_FACTS = {
    "751371": "Host reply: the tracking frames cover a whole drill attempt, the stopwatch value is "
              "the athlete's best attempt and cannot be matched to one attempt, and the Combine "
              "coordinate system is the same as the game one.",
    "752669": "Host reply: the two coordinate systems are the same, the drills are assumed "
              "consistent across years, and the sensors did not change.",
    "757318": "Host reply: the start and end of the defensive back drill are defined (start when X "
              "passes 30 with s above 0.8, back pedal the first 20 yards up to X 50, the left turn "
              "1.5 s after Y passes 24.5, the right break 1.5 s after Y drops below 29.5, two "
              "attempts per drill), and back pedal and transition 45 reaction is uniquely different "
              "by attempt. The medians 2023 11.5 s, 2024 5.9 s, 2025 10.0 s over 239 attempts are "
              "the asker's own measurement. The host did not confirm them and did not say why the "
              "2024 records are shorter.",
    "761103": "Host reply: acceleration is a magnitude and is never negative; it is measured by the "
              "device and is not the same as a difference in speed.",
    "752544": "Host reply: game_tracking holds only the Combine tracking of the selected players of "
              "the 23-25 classes, fewer than 22 per position, separation_at_pass_forward is computed "
              "for every defender before the filter, and career_successes holds the regular season "
              "only.",
}
# Published by the questioner in thread 757318. Not a host figure.
REFERENCE_DB_DRILL_MEDIAN = {"2023": 11.5, "2024": 5.9, "2025": 10.0}
# A censoring threshold defined by the third party repository ptkguedes, not by the host.
THIRD_PARTY_TRIM_THRESHOLD = 5.5

# --- small utilities -----------------------------------------------------------


def log(message):
    print(message, flush=True)


def ensure_dirs():
    for path in (DATA_DIR, RAW_DIR, DERIVED_DIR, REPORT_DIR):
        os.makedirs(path, exist_ok=True)


def resolve_data_dir(explicit=None):
    """The folder that holds the competition CSVs.

    Order: explicit argument, NFL_DATA_DIR environment variable, data/raw, data.
    """
    candidates = [
        explicit or os.environ.get("NFL_DATA_DIR"),
        RAW_DIR,
        DATA_DIR,
    ]
    for candidate in candidates:
        if candidate and os.path.isdir(candidate):
            if any(name.endswith(".csv") for name in os.listdir(candidate)):
                return os.path.abspath(candidate)
    return None


def data_files(data_dir):
    """The competition CSV files present in a folder, keyed by file name."""
    if not data_dir:
        return {}
    return {
        name: os.path.join(data_dir, name)
        for name in sorted(os.listdir(data_dir))
        if name.lower().endswith(".csv")
    }


def expected_files_status(files):
    """(requirement, present) for every expected file.

    A requirement that ends in "*" is a prefix and matches any file that starts
    with it. That is how the three game tracking seasons are covered by one
    requirement, and how the fixture set's single combined file is covered too.
    """
    names = set(files)
    status = []
    for name in EXPECTED_FILES:
        if name.endswith("*"):
            prefix = name[:-1]
            status.append((prefix + "*.csv", any(f.startswith(prefix) for f in names)))
        else:
            status.append((name, name in names))
    return status


def disk_free_bytes(path):
    usage = shutil.disk_usage(path)
    return usage.free


def human_bytes(value):
    value = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024


def sha256_file(path, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def csv_header(path):
    """The column names of a CSV file, without reading the body."""
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for row in reader:
            return [column.strip() for column in row]
    return []


def iter_rows(path, limit=None):
    """Stream a CSV as dicts. Empty cells come back as None."""
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader):
            if limit is not None and index >= limit:
                return
            yield {key: (value if value not in ("", None) else None) for key, value in row.items()}


def expanded_feature_columns(path, sample_rows=2000):
    """How many features a row can be expanded into, and how many raw columns there are.

    Some files carry a column whose value is a list or a nested object, for example a
    per player summary. The raw column count and the expanded feature count are two
    different numbers, and the difference is exactly the kind of thing that gets
    quoted as a contradiction. Both are reported.
    """
    header = csv_header(path)
    raw = len(header)
    expanded = raw
    detail = []
    for column in header:
        values = []
        for row in iter_rows(path, limit=sample_rows):
            value = row.get(column)
            if value:
                values.append(value)
            if len(values) >= 50:
                break
        widest = 1
        kind = "scalar"
        for value in values:
            text = str(value).strip()
            if text.startswith(("[", "{")):
                try:
                    parsed = json.loads(text)
                except (ValueError, TypeError):
                    continue
                if isinstance(parsed, dict):
                    widest = max(widest, len(parsed))
                    kind = "nested object"
                elif isinstance(parsed, list):
                    widest = max(widest, len(parsed))
                    kind = "list"
            elif "|" in text:
                widest = max(widest, len(text.split("|")))
                kind = "pipe separated"
        if widest > 1:
            expanded += widest - 1
            detail.append((column, kind, widest))
    return {"raw_columns": raw, "expanded_columns": expanded, "nested_columns": detail}


def mann_whitney_u(left, right):
    """Mann Whitney U with a tie corrected normal approximation.

    Returns (u, p) where p is the two sided p value under the null of no difference.
    Standard library only: this machine has no scipy.
    """
    import math
    left = sorted(left)
    right = sorted(right)
    n1, n2 = len(left), len(right)
    if n1 == 0 or n2 == 0:
        return None, None
    combined = sorted([(value, 0) for value in left] + [(value, 1) for value in right])
    ranks = [0.0] * len(combined)
    index = 0
    tie_term = 0.0
    while index < len(combined):
        end = index
        while end + 1 < len(combined) and combined[end + 1][0] == combined[index][0]:
            end += 1
        average = (index + end + 2) / 2.0
        for position in range(index, end + 1):
            ranks[position] = average
        size = end - index + 1
        tie_term += size ** 3 - size
        index = end + 1
    rank_sum_left = sum(ranks[i] for i, item in enumerate(combined) if item[1] == 0)
    u1 = rank_sum_left - n1 * (n1 + 1) / 2.0
    u2 = n1 * n2 - u1
    u = min(u1, u2)
    mean_u = n1 * n2 / 2.0
    n = n1 + n2
    sigma = math.sqrt((n1 * n2 / 12.0) * ((n + 1) - tie_term / (n * (n - 1.0))))
    if sigma <= 0:
        return u, 1.0
    z = (u - mean_u) / sigma
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return u, p


def spearman(left, right):
    """Spearman rank correlation and its two sided p value, standard library only."""
    import math
    if len(left) != len(right) or len(left) < 3:
        return None, None
    def ranks(values):
        order = sorted(range(len(values)), key=lambda i: values[i])
        result = [0.0] * len(values)
        index = 0
        while index < len(order):
            end = index
            while end + 1 < len(order) and values[order[end + 1]] == values[order[index]]:
                end += 1
            average = (index + end + 2) / 2.0
            for position in range(index, end + 1):
                result[order[position]] = average
            index = end + 1
        return result
    rank_left = ranks(list(left))
    rank_right = ranks(list(right))
    n = len(rank_left)
    mean = (n + 1) / 2.0
    num = sum((a - mean) * (b - mean) for a, b in zip(rank_left, rank_right))
    den_left = math.sqrt(sum((a - mean) ** 2 for a in rank_left))
    den_right = math.sqrt(sum((b - mean) ** 2 for b in rank_right))
    if den_left == 0 or den_right == 0:
        return None, None
    rho = num / (den_left * den_right)
    t = rho * math.sqrt((n - 2) / (1 - rho ** 2)) if abs(rho) < 1 else None
    if t is None:
        return rho, 0.0
    p = math.erfc(abs(t) / math.sqrt(2.0))
    return rho, p


def naive_newline_rows(path):
    """The row count a naive reader would report: one row per newline.

    A field with an embedded newline inside quotes makes this count too low, which is
    exactly the failure mode the reconciliation step looks for.
    """
    newlines = 0
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            newlines += chunk.count(b"\n")
    return max(newlines - 1, 0)


def row_count_report(path, embedded_limit=20):
    """Logical rows, naive rows, the difference, and where the difference comes from.

    The csv module resolves quoted fields, so a value with an embedded newline counts as
    one row. The naive count does not.
    """
    logical = 0
    embedded = []
    header = []
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for index, row in enumerate(reader):
            if index == 0:
                header = row
                continue
            logical += 1
            if any("\n" in field or "\r" in field for field in row) and len(embedded) < embedded_limit:
                embedded.append(logical)
    naive = naive_newline_rows(path)
    return {
        "file": os.path.basename(path),
        "logical_rows": logical,
        "naive_rows": naive,
        "difference": logical - naive,
        "columns": len(header),
        "header": header,
        "rows_with_embedded_newlines": embedded,
    }


def count_rows(path, exact_upto_bytes=None):
    """The row count, always by logical row.

    The earlier version counted by newline above 200 MiB and by csv below it. That
    mixed two definitions in one number set. Now every count is a logical row, and the
    naive count is reported next to it by row_count_report().
    """
    report = row_count_report(path)
    return report["logical_rows"], "logical rows (csv parsed)"


def infer_type(values):
    """Infer a column type from sample values: int, float, bool, date, id, string."""
    seen = set()
    ints = floats = dates = 0
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text in seen:
            continue
        seen.add(text)
        if re.fullmatch(r"-?\d+", text):
            ints += 1
        elif re.fullmatch(r"-?\d+\.\d+([eE][-+]?\d+)?", text):
            floats += 1
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}:\d{2})?", text):
            dates += 1
    total = ints + floats + dates
    if total == 0:
        return "string"
    if ints == total:
        return "int"
    if ints + floats == total:
        return "float"
    if dates == total:
        return "datetime"
    if floats / total > 0.9:
        return "float (with some non numeric values)"
    return "string"


def normalize_entity(value):
    """Canonical form of a person or team name, for alias detection.

    Lower case, strip accents, drop punctuation, drop the usual name suffixes and
    collapse whitespace. Two raw names that normalize to the same string are a
    candidate alias pair.
    """
    if not value:
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.lower().strip()
    text = text.replace("'", "").replace("’", "")
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", text)
    text = re.sub(r"\b(jr|sr|ii|iii|iv|jr\.|sr\.)\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _boundary_match(candidate, header):
    """Does `candidate` occur in `header` at a token boundary?

    "name" inside "drill_name" is a token boundary match, but it is the wrong
    answer: the column holds a drill, not a person. A candidate shorter than
    five characters is therefore never matched partially, and a longer one has
    to land on a separator rather than inside a word.
    """
    low_header = header.lower()
    low_candidate = candidate.lower()
    start = 0
    while True:
        index = low_header.find(low_candidate, start)
        if index < 0:
            return False
        before_ok = index == 0 or not low_header[index - 1].isalnum()
        end = index + len(low_candidate)
        after_ok = end == len(low_header) or not low_header[end].isalnum()
        if before_ok and after_ok:
            return True
        start = index + 1


def resolve_column(headers, candidates, label=""):
    """Find the first candidate column in headers.

    Returns (column or None, note). The note is written into the report so a reader
    can see which real column a check used, and which candidates were missing.
    """
    lowered = {header.lower(): header for header in headers}
    for candidate in candidates:
        if candidate in lowered:
            return lowered[candidate], f"used '{lowered[candidate]}'"
    for candidate in candidates:
        # A short or generic candidate matched inside a longer word picks the wrong
        # column more often than not, so partial matching needs a candidate long
        # enough to be specific and a match that lands on a token boundary.
        if len(candidate) < 5:
            continue
        for header in headers:
            if _boundary_match(candidate, header):
                return header, f"used '{header}' by partial match for '{candidate}'"
    return None, f"none of {candidates} found in {label or 'the file'}"


def write_report(name, lines):
    """Write a markdown report and print where it went."""
    ensure_dirs()
    path = os.path.join(REPORT_DIR, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines).rstrip() + "\n")
    log(f"report written: {path}")
    return path


def table(headers, rows):
    """Render a markdown table."""
    out = ["| " + " | ".join(str(h) for h in headers) + " |",
           "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append("| " + " | ".join("" if cell is None else str(cell) for cell in row) + " |")
    return out


def percentile(values, fraction):
    """Percentile of a sorted-able list, without numpy."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = fraction * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def describe(values):
    """Median, p10, p90, min, max of a numeric list."""
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "min": round(min(values), 3),
        "p10": round(percentile(values, 0.10), 3),
        "median": round(percentile(values, 0.50), 3),
        "p90": round(percentile(values, 0.90), 3),
        "max": round(max(values), 3),
        "mean": round(sum(values) / len(values), 3),
    }


def kaggle_available():
    """Whether a usable Kaggle client and credentials are on this machine."""
    problems = []
    credentials = os.path.expanduser("~/.kaggle/kaggle.json")
    if not os.path.exists(credentials):
        problems.append(f"missing {credentials}")
    if shutil.which("kaggle") is None:
        try:
            import kaggle  # noqa: F401
        except Exception:
            problems.append("the `kaggle` CLI and the `kaggle` python package are both missing")
    return (not problems), problems


def banner_is_fixture(data_dir):
    """True when the data folder is the structural stand-in, not the real data."""
    marker = os.path.join(data_dir, "THIS_IS_A_SCHEMA_STANDIN.txt")
    return os.path.exists(marker)


def fixture_warning(data_dir):
    """The banner every report must carry when it was built on the stand-in."""
    if not banner_is_fixture(data_dir):
        return []
    return [
        "> **This report was produced against the structural stand-in in `fixtures/`, not "
        "against the competition data.** It shows that the scripts run end to end and that "
        "the checks are wired correctly. **No number in it is a finding about the "
        "competition data.** Download the real files with `scripts/01_download.py` and "
        "re-run to get real results.",
        "",
    ]


# --- tracking file schema resolution ---------------------------------------------
# The competition schema is read from the files at run time; nothing below is a
# hard-coded column list. Each candidate list is a fallback chain and the report
# always prints which real column was used, or that none was found.

TRACKING_CANDIDATES = {
    "player_id": ["player_id", "nfl_id", "playerid", "id"],
    "player_name": ["player_name", "name", "player_full_name"],
    "attempt_id": ["play_id", "attempt_id", "attempt", "trial_id", "game_id"],
    "event_id": ["event_id", "session_id", "combine_event", "event_date"],
    "frame_id": ["frame_id", "frame", "frame_num"],
    "time_column": ["datetime", "time", "timestamp", "time_elapsed"],
    "event": ["event", "event_name", "phase", "drill", "activity"],
    "speed": ["s", "speed", "velocity_total"],
    "acceleration": ["ax", "acceleration", "a"],
    "position": ["position", "player_position", "pos"],
    "height": ["player_height", "height"],
    "weight": ["player_weight", "weight"],
}

# The official stopwatch columns of the combine, with the drills they belong to.
# The official combine_results.csv names its stopwatch values after the drill, and only
# three of them are times: forty, three_cone and short_shuttle. bench_reps is a count of
# repetitions, and vertical and broad_jump are inches, so none of the three is compared
# with an attempt duration. ten_yd_split is the 10 yard split of the 40, not the 40
# itself, so it is left out for the same reason.
STOPWATCH_CANDIDATES = {
    "40_yard_dash": ["time_40_yard_dash", "forty_time", "time_40yd", "forty_yard_dash_time", "forty"],
    "60_yard_shuttle": ["time_60_yard_shuttle", "shuttle_60_time", "time_60yd_shuttle"],
    "3_cone_drill": ["time_3_cone_drill", "three_cone_drill", "time_3_cone", "three_cone_drill_time", "three_cone"],
    "20_yard_shuttle": ["time_20_yard_shuttle", "shuttle_20_time", "time_20yd_shuttle", "short_shuttle"],
    "bench_press": ["time_bench_press", "bench_press_time"],
    "broad_jump": ["time_broad_jump", "broad_jump_time"],
    "vertical_jump": ["time_vertical_jump", "vertical_jump_time"],
}


# The attempt level file may carry the duration of the attempt as a column, or the
# frames of the attempt. Both are handled; the script reports which one it found.
DURATION_CANDIDATES = ["duration_seconds", "duration", "attempt_duration", "drill_duration",
                       "elapsed", "elapsed_seconds", "time_seconds", "seconds"]
DRILL_CANDIDATES = ["drill", "drill_name", "event", "event_name", "activity", "activity_name"]
CLASS_CANDIDATES = ["draft_year", "draft_class", "class_year", "season", "year"]
FRAME_KIND_CANDIDATES = ["frame_type", "tracking_type", "entity_type"]


def resolve_duration_column(headers, label=""):
    """The column that holds the duration of an attempt, when there is one."""
    return resolve_column(headers, DURATION_CANDIDATES, label)


def resolve_drill_column(headers, label=""):
    """The column that names the drill an attempt belongs to."""
    return resolve_column(headers, DRILL_CANDIDATES, label)


def resolve_class_column(headers, label=""):
    """The column that names the draft class of an attempt."""
    return resolve_column(headers, CLASS_CANDIDATES, label)


def resolve_frame_kind_column(headers, label=""):
    """The column that says whether a row is a PLAYER frame or a BALL frame."""
    return resolve_column(headers, FRAME_KIND_CANDIDATES, label)


def load_draft_classes(players_path):
    """Map every player id to its draft class, read from the players table."""
    classes = {}
    if not players_path or not os.path.exists(players_path):
        return classes
    header = csv_header(players_path)
    id_col, _ = resolve_column(header, ["player_id", "nfl_id", "id"], players_path)
    class_col, _ = resolve_column(header, CLASS_CANDIDATES, players_path)
    if not id_col:
        return classes
    for row in iter_rows(players_path):
        identifier = row.get(id_col)
        if identifier is None:
            continue
        classes[str(identifier)] = str(row.get(class_col)) if class_col else ""
    return classes


def resolve_tracking_schema(headers, label=""):
    """Resolve the tracking columns the checks need, and report what was used."""
    schema = {}
    notes = []
    for key, candidates in TRACKING_CANDIDATES.items():
        column, note = resolve_column(headers, candidates, label)
        schema[key] = column
        notes.append(f"- {key}: {note}")
    return schema, notes


def resolve_stopwatch_columns(headers, label=""):
    """The official stopwatch columns present in a combine results file."""
    found = {}
    notes = []
    for drill, candidates in STOPWATCH_CANDIDATES.items():
        column, note = resolve_column(headers, candidates, label)
        if column:
            found[drill] = column
        notes.append(f"- {drill}: {note}")
    return found, notes


def parse_time_seconds(value):
    """Seconds from a timestamp string or a plain number."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        pass
    import datetime
    for pattern in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f",
                    "%Y-%m-%dT%H:%M:%S", "%H:%M:%S.%f", "%H:%M:%S"):
        try:
            moment = datetime.datetime.strptime(text, pattern)
            return moment.timestamp()
        except ValueError:
            continue
    return None


def read_combine_attempts(path, classes_by_id=None):
    """Read a Combine tracking file into attempts.

    The file may hold one row per attempt, with the duration in a column, or the
    frames of an attempt, with the duration as the span of the frames. The draft class
    comes from a class column when the file has one, otherwise from the players table.
    Returns (attempts, notes); the notes say which of the two shapes was found.
    """
    classes_by_id = classes_by_id or {}
    header = csv_header(path)
    schema, notes = resolve_tracking_schema(header, os.path.basename(path))
    duration_col, duration_note = resolve_duration_column(header, os.path.basename(path))
    drill_col, drill_note = resolve_drill_column(header, os.path.basename(path))
    class_col, class_note = resolve_class_column(header, os.path.basename(path))
    player_col = schema["player_id"]
    attempt_col = schema["attempt_id"]
    time_col = schema["time_column"]
    event_col = schema.get("event_id")

    attempts = {}

    def key_of(row, index):
        """The identity of one drill attempt.

        The official attempt count of the tracking file is the number of distinct
        (event_id, nfl_id, drill_name, attempt) groups, so the key has to carry all
        four when the file has them. The player stays first because the callers
        read key[0] as the player id. A file without those columns falls back to
        the player and the row order.
        """
        parts = [row.get(player_col)]
        if event_col:
            parts.append(row.get(event_col))
        if drill_col:
            parts.append(row.get(drill_col))
        if attempt_col:
            parts.append(row.get(attempt_col))
        else:
            parts.append(index)
        return tuple(parts)

    for index, row in enumerate(iter_rows(path)):
        if player_col and row.get(player_col) is None:
            continue
        key = key_of(row, index)
        entry = attempts.get(key)
        if entry is None:
            draft_class = ""
            if class_col and row.get(class_col):
                draft_class = str(row.get(class_col))
            elif player_col:
                draft_class = classes_by_id.get(str(row.get(player_col)), "")
            entry = {
                "duration": None, "frames": 0, "start": None, "end": None,
                "class": draft_class, "drill": (row.get(drill_col) or "") if drill_col else "",
                "player": row.get(player_col),
                "events": Counter(),
            }
            attempts[key] = entry
        entry["frames"] += 1
        if drill_col and row.get(drill_col):
            entry["events"][str(row.get(drill_col))] += 1
        if duration_col and row.get(duration_col) is not None:
            try:
                value = float(str(row.get(duration_col)))
            except (TypeError, ValueError):
                value = None
            if value is not None:
                entry["duration"] = value
        if time_col and row.get(time_col):
            stamp = str(row.get(time_col))
            entry["start"] = stamp if entry["start"] is None else min(entry["start"], stamp)
            entry["end"] = stamp if entry["end"] is None else max(entry["end"], stamp)

    for entry in attempts.values():
        if entry["duration"] is None and entry["start"] and entry["end"]:
            # The start and the end are timestamp strings. The span has to be worked
            # out on parsed values, never by subtracting one string from another.
            start_seconds = parse_time_seconds(entry["start"])
            end_seconds = parse_time_seconds(entry["end"])
            if start_seconds is not None and end_seconds is not None:
                entry["duration"] = end_seconds - start_seconds
        if not entry["drill"]:
            entry["drill"] = "(unlabelled)"
    level = "one row per attempt" if duration_col else ("frames per attempt" if attempt_col else "rows")
    notes = notes + [
        f"- duration: {duration_note}",
        f"- drill: {drill_note}",
        f"- draft class: {class_note}",
        f"- attempt key: player"
        + (f" + {event_col}" if event_col else "")
        + (f" + {drill_col}" if drill_col else "")
        + (f" + {attempt_col}" if attempt_col else " + row order"),
        f"- shape: {level}",
    ]
    return attempts, notes
