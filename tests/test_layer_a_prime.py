"""Unit tests of Layer A'.

Every test runs on synthetic data written to a temporary folder. The official
files are never read for a statistic, and the gate that keeps the run on the
real data behind ``--confirm-freeze`` is tested on its own.

The synthetic file set is also the stand-in the command line runs on: the
helper :func:`write_stand_in` writes it to a folder, so the layer can be
exercised end to end on a machine that has no competition data.
"""

import csv
import datetime
import os
import re
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(TESTS_DIR)
SCRIPTS_DIR = os.path.join(NFL_DIR, "src")
if not os.path.isdir(SCRIPTS_DIR):
    SCRIPTS_DIR = os.path.join(NFL_DIR, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import layer_a_prime  # noqa: E402
from layer_a import stats, verdicts  # noqa: E402

YEARS = ("2023", "2024", "2025")

#: The drill of the stand-in that Layer A keeps green: every athlete takes it in
#: every year, with the same duration, and the host published a protocol for it.
DRILL_GREEN = "FORTY_YARD_DASH"

#: The drill of the stand-in that Layer A flags: a DB drill whose coverage falls
#: in 2024 and whose durations run the other way.
DRILL_FLAGGED = "BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL"

#: The athletes of the class DB and of the class WR in every draft year.
N_DB = 12
N_WR = 8

#: The prospects who never made it to the field: they are measured at the
#: Combine and they have no play, so the linkage leaves them out.
NO_ON_FIELD = ("wr202300", "db202500")

TRACKING_HEADER = [
    "draft_year", "event_id", "nfl_id", "entity_type", "time", "drill_type",
    "drill_name", "attempt", "x", "y", "s", "a", "dis", "dir",
]
RESULTS_HEADER = [
    "draft_year", "nfl_id", "combine_position", "combine_height", "combine_weight",
    "forty",
]
PLAYERS_HEADER = [
    "nfl_id", "display_name", "draft_year", "nfl_position", "birth_date",
    "college_name", "college_conference", "draft_round", "draft_pick_within_round",
    "draft_overall_pick",
]
GAMES_HEADER = [
    "game_id", "game_key", "season", "season_type", "week", "home_team_abbr",
    "visitor_team_abbr",
]
GAME_TRACKING_HEADER = [
    "game_id", "play_id", "nfl_id", "entity_type", "time", "x", "y", "s", "a",
    "dis", "o", "dir", "event",
]
PLAYER_PLAY_HEADER = [
    "game_id", "play_id", "team_abbr", "nfl_id", "lined_up_position",
    "play_description", "quarter", "down", "yards_to_go",
]

#: Quantities the layer must never produce.
FORBIDDEN_TOKENS = [
    "translation",
    "reliability",
    "split_half",
    "split-half",
    "cronbach",
    "stopwatch",
    "draft_market",
    "draft-market",
    "out_of_sample",
    "r_squared",
]


def write_csv(path, header, rows):
    """Write a CSV file with a header."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def iso(moment):
    """A timestamp in the format of the tracking files."""
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + "%03d" % (moment.microsecond // 1000)


class SyntheticData(object):
    """A small file set in the schema of the competition.

    * three draft years, twelve athletes of the class DB and eight of the class WR
    * ``FORTY_YARD_DASH`` is taken by every athlete of every year with the same
      duration, so Layer A keeps it green
    * ``BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL`` is a DB drill whose durations run
      the other way and whose coverage falls in 2024, so Layer A flags it
    * three game tracking files, each holding two regular season games, a pre
      season game and a post season game. The frames of the pre season and of
      the post season carry a speed of 90 and more, and every play carries a
      ball row of a speed of 99, so a reader that forgets a filter sees it.
    """

    def __init__(self):
        self.players = []
        self.results = []
        self.tracking = []
        self.games = []
        self.game_tracking = {year: [] for year in YEARS}
        self.player_play = []
        self._build()

    # --- the Combine side -----------------------------------------------------

    def athletes(self):
        """Every athlete: (draft_year, nfl_id, position, index)."""
        for year in YEARS:
            for index in range(N_DB):
                yield year, "db%s%02d" % (year, index), "DB", index
            for index in range(N_WR):
                yield year, "wr%s%02d" % (year, index), "WR", index

    def forty_duration(self, position, index):
        """The duration of the green drill, the same in every draft year."""
        base = 4.0 if position == "DB" else 4.5
        return base + 0.05 * index

    def back_duration(self, index, year):
        """The duration of the flagged drill: the other way round, and moved in 2024."""
        duration = 8.0 - 0.1 * index
        if index == 11:
            duration = 6.95
        if year == "2024":
            duration -= 1.0
        return duration

    def _attempt_rows(self, year, event_id, nfl_id, drill_type, drill_name, attempt,
                      duration, start):
        """The frames of one attempt, the first and the last one apart by the duration."""
        rows = []
        count = int(round(duration / 0.1)) + 1
        for index in range(count):
            offset = duration if index == count - 1 else index * 0.1
            rows.append([
                year, event_id, nfl_id, "PLAYER",
                iso(start + datetime.timedelta(seconds=offset)),
                drill_type, drill_name, attempt,
                "1.0", "2.0", "3.0", "4.0", "5.0", "6.0",
            ])
        return rows

    # --- the game side --------------------------------------------------------

    def base_speed(self, position, index):
        """The first speed of the series of an athlete."""
        return 8.0 + 0.1 * index

    def season_athletes(self, year):
        """The athletes tracked in a season: the class of the year, and the class
        of 2023 as well in the season of 2024, so that the pooled variant of the
        outcome differs from the variant that reads the athlete's own season."""
        for draft_year, nfl_id, position, index in self.athletes():
            if draft_year == year:
                yield draft_year, nfl_id, position, index, 0.0
            elif draft_year == "2023" and year == "2024":
                yield draft_year, nfl_id, position, index, 5.0

    def _build(self):
        for year, nfl_id, position, index in self.athletes():
            self.players.append([
                nfl_id, "Athlete %s %d" % (nfl_id, index), year,
                "CB" if position == "DB" else "WR", "2004-01-01", "College",
                "Conference", 1, index + 1, index + 1,
            ])
            self.results.append([
                year, nfl_id, position, "72.0", "200", "4.5",
            ])
            start = datetime.datetime(int(year), 2, 28, 10, 0, 0)
            for attempt in (1, 2):
                self.tracking.extend(self._attempt_rows(
                    year, "evt_forty_%s" % nfl_id, nfl_id, "FORTY_YARD_DASH",
                    DRILL_GREEN, attempt, self.forty_duration(position, index), start,
                ))
            if position != "DB":
                continue
            if year == "2024" and index >= 9:
                # the coverage of the flagged drill falls in 2024
                continue
            for attempt in (1, 2):
                self.tracking.extend(self._attempt_rows(
                    year, "evt_back_%s" % nfl_id, nfl_id, "SKILL_DRILLS_DB",
                    DRILL_FLAGGED, attempt, self.back_duration(index, year),
                    start + datetime.timedelta(hours=1),
                ))

        for year in YEARS:
            for index, season_type in enumerate(("REG", "REG", "PRE", "POST")):
                game_id = int(year) * 100000 + index + 1
                self.games.append([
                    game_id, 59000 + index, int(year), season_type, index + 1,
                    "KC", "DEN",
                ])
                shift = 0.0 if season_type == "REG" else 90.0
                for _draft_year, nfl_id, position, index, carried in self.season_athletes(year):
                    base = self.base_speed(position, index) + shift + carried
                    for frame in range(10):
                        self.game_tracking[year].append([
                            game_id, game_id * 10 + 1, nfl_id, "PLAYER",
                            iso(datetime.datetime(int(year), 9, 10, 12, 0, 0)
                                + datetime.timedelta(seconds=frame)),
                            "1.0", "2.0", "%.1f" % (base + frame), "0.1", "0.2",
                            "180.0", "90.0", "play_start",
                        ])
                    # the ball of the play: a reader that forgets the entity
                    # filter keeps this row and the speed of 99 with it
                    self.game_tracking[year].append([
                        game_id, game_id * 10 + 1, nfl_id, "BALL",
                        iso(datetime.datetime(int(year), 9, 10, 12, 0, 0)),
                        "1.0", "2.0", "99.0", "0.1", "0.2", "180.0", "90.0", "play_start",
                    ])

        for draft_year, nfl_id, position, index in self.athletes():
            if nfl_id in NO_ON_FIELD:
                continue
            for index_game, season_type in enumerate(("REG", "REG", "PRE", "POST")):
                game_id = int(draft_year) * 100000 + index_game + 1
                self.player_play.append([
                    game_id, game_id * 10 + 1, "KC", nfl_id, position, "pass",
                    1, 1, 10,
                ])

    # --- writing --------------------------------------------------------------

    def write(self, directory):
        """Write the file set and return the paths by name."""
        if not os.path.isdir(directory):
            os.makedirs(directory)
        paths = {
            "combine_tracking.csv": write_csv(
                os.path.join(directory, "combine_tracking.csv"), TRACKING_HEADER, self.tracking
            ),
            "combine_results.csv": write_csv(
                os.path.join(directory, "combine_results.csv"), RESULTS_HEADER, self.results
            ),
            "players.csv": write_csv(
                os.path.join(directory, "players.csv"), PLAYERS_HEADER, self.players
            ),
            "games.csv": write_csv(
                os.path.join(directory, "games.csv"), GAMES_HEADER, self.games
            ),
            "player_play.csv": write_csv(
                os.path.join(directory, "player_play.csv"), PLAYER_PLAY_HEADER, self.player_play
            ),
        }
        for year in YEARS:
            paths["game_tracking_%s.csv" % year] = write_csv(
                os.path.join(directory, "game_tracking_%s.csv" % year),
                GAME_TRACKING_HEADER,
                self.game_tracking[year],
            )
        return paths


def write_stand_in(directory):
    """Write the stand-in file set to a folder and return the folder."""
    SyntheticData().write(directory)
    return directory


def all_keys(value):
    """Every key of a nested structure, as a flat list."""
    keys = []
    if isinstance(value, dict):
        for key, item in value.items():
            keys.append(key)
            keys.extend(all_keys(item))
    elif isinstance(value, list):
        for item in value:
            keys.extend(all_keys(item))
    return keys


def make_cell(drill, year, metrics):
    """A cell in the shape ``layer_a.features.build_cells`` returns."""
    cell = {"drill_name": drill, "draft_year": year, "attempts": [], "athletes": {}}
    for nfl_id, metric in metrics.items():
        cell["athletes"][nfl_id] = {
            "nfl_id": nfl_id,
            "attempts": [],
            "durations_player_only_s": [metric],
            "durations_combined_s": [metric],
            "m": metric,
            "n_attempts": 1,
            "has_ball": False,
        }
    return cell


class LayerAPrimeTestCase(unittest.TestCase):
    """Base class with a temporary folder."""

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.directory = self._temporary.name

    def fixture(self, name="data"):
        """The stand-in file set in a folder of the temporary folder."""
        folder = os.path.join(self.directory, name)
        SyntheticData().write(folder)
        return folder

    def plan(self):
        """The frozen plan files."""
        return (
            layer_a_prime.load_aprime_sets(),
            layer_a_prime.load_thresholds(),
            layer_a_prime.load_drill_lock(),
        )


# --- the gate --------------------------------------------------------------------


class FreezeGateTest(LayerAPrimeTestCase):
    def test_the_run_on_the_repository_data_folder_needs_the_freeze_confirmation(self):
        code = layer_a_prime.main(["--data-dir", layer_a_prime.repository_raw_dir()])
        self.assertEqual(code, 3)

    def test_the_gate_is_the_repository_folder_only(self):
        folder = self.fixture()
        code = layer_a_prime.main(["--data-dir", folder, "--n-bootstrap", "20"])
        self.assertEqual(code, 0)

    def test_the_repository_folder_is_recognised(self):
        self.assertTrue(layer_a_prime.is_repository_raw_dir(layer_a_prime.repository_raw_dir()))
        self.assertFalse(layer_a_prime.is_repository_raw_dir(self.directory))


# --- the outcome side ------------------------------------------------------------


class OutcomeTest(LayerAPrimeTestCase):
    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        self.sets, self.thresholds, self.lock = self.plan()
        self.folder = self.fixture()
        self.files = layer_a_prime.data_files(self.folder)
        self.attempts, _counters = layer_a_prime.features.load_attempts(
            self.files["combine_tracking.csv"]
        )
        self.cells = layer_a_prime.features.build_cells(self.attempts)

    def test_the_percentile_of_the_outcome_is_read_from_the_plan_file(self):
        self.assertAlmostEqual(layer_a_prime.outcome_percentile(self.sets), 0.95)
        broken = {"outcome_metric": {"definition": "the speed of the athlete"}}
        with self.assertRaises(layer_a_prime.OutcomeError):
            layer_a_prime.outcome_percentile(broken)

    def test_the_outcome_keeps_only_the_player_rows(self):
        outcome = layer_a_prime.build_outcome_table(self.files, self.sets, self.cells)
        # the ball row of every play carries a speed of 99; the speed of the
        # athlete is far below it
        self.assertEqual(outcome["entity_filter_applied"], True)
        value = outcome["athletes"]["db202300"]["value"]
        self.assertAlmostEqual(value, 17.0)

    def test_the_outcome_keeps_only_the_regular_season(self):
        outcome = layer_a_prime.build_outcome_table(self.files, self.sets, self.cells)
        # the pre season and the post season games carry a speed of 90 and more
        self.assertEqual(outcome["season_type_counts"].get("REG"), 6)
        self.assertEqual(outcome["season_type_counts"].get("PRE"), 3)
        self.assertEqual(outcome["season_type_counts"].get("POST"), 3)
        self.assertAlmostEqual(outcome["athletes"]["db202300"]["value"], 17.0)

    def test_the_95th_percentile_of_a_known_series(self):
        outcome = layer_a_prime.build_outcome_table(self.files, self.sets, self.cells)
        # the athlete of the class DB with the index 5 has twenty frames of the
        # speeds 8.5 to 9.4, so the 95th percentile is the largest of them
        self.assertAlmostEqual(outcome["athletes"]["db202305"]["value"], 17.5)
        self.assertEqual(outcome["athletes"]["db202305"]["n_frames"], 20)

    def test_the_outcome_is_read_from_the_own_season_of_the_athlete(self):
        rookie = layer_a_prime.build_outcome_table(
            self.files, self.sets, self.cells, variant="rookie"
        )
        pooled = layer_a_prime.build_outcome_table(
            self.files, self.sets, self.cells, variant="all"
        )
        # the class of 2023 is tracked in the season of 2024 as well
        self.assertAlmostEqual(rookie["athletes"]["db202300"]["value"], 17.0)
        self.assertGreater(pooled["athletes"]["db202300"]["value"], 17.0)
        # the class of 2025 is tracked in its own season only
        self.assertAlmostEqual(
            rookie["athletes"]["db202500"]["value"], pooled["athletes"]["db202500"]["value"]
        )

    def test_the_cohort_leaves_out_the_prospects_without_an_on_field_play(self):
        outcome = layer_a_prime.build_outcome_table(self.files, self.sets, self.cells)
        self.assertEqual(outcome["cohort"]["measured"], 60 - len(NO_ON_FIELD))
        for nfl_id in NO_ON_FIELD:
            self.assertEqual(outcome["athletes"][nfl_id]["in_cohort"], False)

    def test_the_outcome_refuses_to_run_without_the_season_marker(self):
        without_games = dict(self.files)
        del without_games["games.csv"]
        with self.assertRaises(layer_a_prime.OutcomeError):
            layer_a_prime.build_outcome_table(without_games, self.sets, self.cells)


# --- the statistics --------------------------------------------------------------


class RhoTest(LayerAPrimeTestCase):
    def test_the_rho_of_a_known_series(self):
        records = [
            {"class": "DB", "x": 1.0, "y": 10.0},
            {"class": "DB", "x": 2.0, "y": 20.0},
            {"class": "DB", "x": 3.0, "y": 30.0},
            {"class": "DB", "x": 4.0, "y": 40.0},
            {"class": "DB", "x": 5.0, "y": 50.0},
        ]
        self.assertAlmostEqual(layer_a_prime.within_class_rho(records), 1.0)

    def test_the_rho_of_a_known_series_with_a_known_rank(self):
        records = [
            {"class": "DB", "x": 1.0, "y": 1.0},
            {"class": "DB", "x": 2.0, "y": 3.0},
            {"class": "DB", "x": 3.0, "y": 2.0},
            {"class": "DB", "x": 4.0, "y": 5.0},
            {"class": "DB", "x": 5.0, "y": 4.0},
        ]
        self.assertAlmostEqual(layer_a_prime.within_class_rho(records), 0.8)

    def test_the_rho_is_computed_inside_the_position_class(self):
        records = []
        for index in range(5):
            records.append({"class": "DB", "x": float(index + 1), "y": float(index + 1)})
        for index in range(5):
            records.append({"class": "WR", "x": float(index + 10), "y": float(index + 1)})
        # inside the class the relation is perfect; the statistic of the pooled
        # sample is not, because the two classes sit at different levels of the
        # measurement
        self.assertAlmostEqual(layer_a_prime.within_class_rho(records), 1.0)
        pooled = stats.spearman(
            [item["x"] for item in records], [item["y"] for item in records]
        )
        self.assertLess(pooled, 1.0)

    def test_a_sample_without_two_athletes_has_no_rho(self):
        self.assertIsNone(layer_a_prime.within_class_rho([{"class": "DB", "x": 1.0, "y": 2.0}]))


class BootstrapTest(LayerAPrimeTestCase):
    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        self.records = [
            {"class": "DB", "x": float(index + 1), "y": float(index + 1)}
            for index in range(8)
        ]

    def test_the_interval_is_the_percentile_interval_of_the_resamples(self):
        summary, _per_class = layer_a_prime.bootstrap_rho(self.records, 200, "seed", 0.05)
        self.assertEqual(summary["n_replicates"], 200)
        self.assertAlmostEqual(summary["estimate"], 1.0)
        self.assertAlmostEqual(summary["ci_low"], 1.0)
        self.assertAlmostEqual(summary["ci_high"], 1.0)

    def test_the_same_seed_gives_the_same_interval(self):
        first, _ = layer_a_prime.bootstrap_rho(self.records, 200, "seed", 0.05)
        second, _ = layer_a_prime.bootstrap_rho(self.records, 200, "seed", 0.05)
        self.assertEqual(first["ci"], second["ci"])

    def test_the_resample_stays_inside_its_position_class(self):
        records = []
        for index in range(6):
            records.append({"class": "DB", "x": float(index + 1), "y": float(index + 1)})
        for index in range(6):
            records.append({"class": "WR", "x": float(index + 1), "y": float(6 - index)})
        _summary, per_class = layer_a_prime.bootstrap_rho(records, 100, "seed", 0.05)
        self.assertEqual(sorted(per_class), ["DB", "WR"])
        self.assertAlmostEqual(per_class["DB"]["estimate"], 1.0)
        self.assertAlmostEqual(per_class["WR"]["estimate"], -1.0)


class DetectionFloorTest(LayerAPrimeTestCase):
    def test_the_floor_is_the_quantile_of_the_null(self):
        records = [
            {"class": "DB", "x": float(index + 1), "y": float(index % 3)}
            for index in range(9)
        ]
        null = layer_a_prime.permutation_null(records, 400, "seed", 0.05)
        self.assertEqual(null["n_replicates"], 400)
        self.assertLessEqual(null["median_abs_rho"], null["min_detectable_abs_rho"])
        self.assertLessEqual(null["min_detectable_abs_rho"], 1.0)

    def test_the_floor_falls_when_the_sample_grows(self):
        small = [
            {"class": "DB", "x": float(index + 1), "y": float(index % 3)}
            for index in range(8)
        ]
        large = [
            {"class": "DB", "x": float(index + 1), "y": float(index % 5)}
            for index in range(40)
        ]
        floor_small = layer_a_prime.permutation_null(small, 400, "seed", 0.05)
        floor_large = layer_a_prime.permutation_null(large, 400, "seed", 0.05)
        self.assertLess(floor_large["min_detectable_abs_rho"], floor_small["min_detectable_abs_rho"])

    def test_a_sample_without_two_athletes_has_no_floor(self):
        null = layer_a_prime.permutation_null(
            [{"class": "DB", "x": 1.0, "y": 2.0}], 50, "seed", 0.05
        )
        self.assertIsNone(null["min_detectable_abs_rho"])


# --- A'-1 ------------------------------------------------------------------------


class APrimeOneTest(LayerAPrimeTestCase):
    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        self.sets, self.thresholds, self.lock = self.plan()
        self.position_class = {"a": "DB", "b": "DB", "c": "DB", "d": "DB"}
        self.cells = {
            ("DRILL_A", "2023"): make_cell(
                "DRILL_A", "2023", {"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}
            ),
            ("DRILL_B", "2023"): make_cell(
                "DRILL_B", "2023", {"a": 4.0, "b": 3.0, "c": 2.0, "d": 1.1}
            ),
        }
        self.lock = {
            "drills": [
                {"drill_name": "DRILL_A", "drill_type": "T_A", "order_index": 0},
                {"drill_name": "DRILL_B", "drill_type": "T_B", "order_index": 1},
            ]
        }
        self.verdicts = {
            "DRILL_A": {"drill": "DRILL_A", "verdict": verdicts.GREEN, "rules_fired": "none"},
            "DRILL_B": {"drill": "DRILL_B", "verdict": verdicts.YELLOW, "rules_fired": "protocol"},
        }
        self.outcome = {
            "a": {"value": 20.0},
            "b": {"value": 21.0},
            "c": {"value": 22.0},
            "d": {"value": 23.0},
        }

    def test_the_rank_inversions_are_counted_and_listed(self):
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, self.verdicts, self.lock, self.outcome
        )
        self.assertEqual(result["status"], "computed")
        self.assertEqual(result["flagged_drill"], "DRILL_B")
        self.assertEqual(result["baseline_set_kind"], "green")
        # the ranking without the flagged drill is d, c, b, a and the ranking
        # with it is d, a, b, c: a and c change their place, and the three
        # pairs (a, b), (a, c) and (b, c) change their order
        self.assertEqual(result["n_rank_changes"], 2)
        self.assertEqual(result["n_pairwise_inversions"], 3)
        changed = {item["nfl_id"]: item["rank_change"] for item in result["inverted_athletes"]}
        self.assertEqual(changed, {"a": -2, "c": 2})

    def test_the_outcome_distribution_of_the_inverted_athletes_is_reported(self):
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, self.verdicts, self.lock, self.outcome
        )
        distribution = result["outcome_distribution"]
        self.assertEqual(distribution["n"], 2)
        self.assertEqual(distribution["values"], [20.0, 22.0])
        self.assertAlmostEqual(distribution["median"], 21.0)

    def test_the_report_carries_no_p_value_and_no_coefficient(self):
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, self.verdicts, self.lock, self.outcome
        )
        keys = all_keys(result)
        for key in keys:
            self.assertNotIn("p_value", key)
            self.assertNotIn("coefficient", key)
            self.assertNotIn("effect_size", key)
        self.assertIn("no p value", result["reporting_constraints"])

    def test_an_empty_green_set_falls_back_to_the_unflagged_drills(self):
        all_flagged = {
            "DRILL_A": {
                "drill": "DRILL_A", "verdict": verdicts.YELLOW, "rules_fired": "protocol",
            },
            "DRILL_B": {"drill": "DRILL_B", "verdict": verdicts.RED, "rules_fired": "d"},
        }
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, all_flagged, self.lock, self.outcome
        )
        self.assertEqual(result["baseline_set_kind"], "all_but_the_flagged_one")
        # both drills are flagged, so the first one of the frozen order is the
        # flagged drill and the baseline is the other one
        self.assertEqual(result["flagged_drill"], "DRILL_A")
        self.assertEqual(result["baseline_drills"], ["DRILL_B"])
        self.assertIn("green set is empty", result["baseline_set_note"])

    def test_a_run_without_a_flagged_drill_reports_the_null(self):
        all_green = {
            "DRILL_A": {"drill": "DRILL_A", "verdict": verdicts.GREEN, "rules_fired": "none"},
            "DRILL_B": {"drill": "DRILL_B", "verdict": verdicts.GREEN, "rules_fired": "none"},
        }
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, all_green, self.lock, self.outcome
        )
        self.assertEqual(result["status"], "H4_null")
        self.assertEqual(result["n_rank_changes"], 0)


class APrimeOneOnTheFileSetTest(LayerAPrimeTestCase):
    """A'-1 on the whole file set, the way the run does it."""

    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        self.sets, self.thresholds, self.lock = self.plan()
        self.folder = self.fixture()
        self.files = layer_a_prime.data_files(self.folder)
        attempts, _counters = layer_a_prime.features.load_attempts(
            self.files["combine_tracking.csv"]
        )
        self.cells = layer_a_prime.features.build_cells(attempts)
        self.position_class = layer_a_prime.features.load_position_classes(
            self.files["combine_results.csv"]
        )
        players = layer_a_prime.features.load_players(self.files["players.csv"])
        classes_by_drill = layer_a_prime.features.position_classes_by_drill(
            self.cells, self.position_class
        )
        coverage = layer_a_prime.features.compute_coverage(
            self.cells, players, self.position_class, classes_by_drill
        )
        self.verdicts = layer_a_prime.compute_verdicts(
            self.cells, self.position_class, coverage, 40, 20261210
        )
        self.outcome = layer_a_prime.build_outcome_table(
            self.files, self.sets, self.cells
        )["athletes"]

    def test_the_green_set_gives_a_ranking_and_the_inversions_are_counted(self):
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, self.verdicts, self.lock, self.outcome
        )
        self.assertEqual(result["baseline_set_kind"], "green")
        self.assertEqual(result["baseline_drills"], [DRILL_GREEN])
        self.assertGreater(result["n_rank_changes"], 0)
        self.assertGreater(result["n_pairwise_inversions"], 0)
        self.assertEqual(
            result["outcome_distribution"]["n"], result["n_rank_changes"]
        )

    def test_an_empty_green_set_still_produces_a_ranking(self):
        all_flagged = {
            drill: dict(record, verdict=verdicts.YELLOW)
            for drill, record in self.verdicts.items()
        }
        result = layer_a_prime.compute_a_prime_1(
            self.cells, self.position_class, all_flagged, self.lock, self.outcome
        )
        self.assertEqual(result["baseline_set_kind"], "all_but_the_flagged_one")
        self.assertIn("green set is empty", result["baseline_set_note"])
        # the ranking of the class is built from the drills the class took, so
        # it is not empty even though the frozen list holds 56 drills
        self.assertGreater(result["n_rank_changes"], 0)
        self.assertTrue(result["detail"])
        self.assertEqual(result["detail"][0]["n_drills_in_the_baseline"], 1)


# --- A'-2 ------------------------------------------------------------------------


class APrimeTwoTest(LayerAPrimeTestCase):
    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        self.sets, self.thresholds, self.lock = self.plan()
        self.folder = self.fixture()
        self.files = layer_a_prime.data_files(self.folder)
        self.attempts, _counters = layer_a_prime.features.load_attempts(
            self.files["combine_tracking.csv"]
        )
        self.cells = layer_a_prime.features.build_cells(self.attempts)
        self.position_class = layer_a_prime.features.load_position_classes(
            self.files["combine_results.csv"]
        )
        self.players = layer_a_prime.features.load_players(self.files["players.csv"])
        self.classes_by_drill = layer_a_prime.features.position_classes_by_drill(
            self.cells, self.position_class
        )
        self.coverage = layer_a_prime.features.compute_coverage(
            self.cells, self.players, self.position_class, self.classes_by_drill
        )
        self.verdicts = layer_a_prime.compute_verdicts(
            self.cells, self.position_class, self.coverage, 40, 20261210
        )
        self.outcome = layer_a_prime.build_outcome_table(
            self.files, self.sets, self.cells
        )["athletes"]

    def test_the_green_drill_is_green_and_the_other_one_is_flagged(self):
        self.assertEqual(self.verdicts[DRILL_GREEN]["verdict"], verdicts.GREEN)
        self.assertNotEqual(self.verdicts[DRILL_FLAGGED]["verdict"], verdicts.GREEN)

    def test_the_cells_carry_the_count_the_estimate_the_interval_and_the_floor(self):
        result = layer_a_prime.compute_a_prime_2(
            self.cells, self.position_class, self.verdicts, self.lock,
            self.outcome, 200, 20261210, 0.05,
        )
        cell = [
            item for item in result["cells"]
            if item["drill_name"] == DRILL_GREEN and item["draft_year"] == "2023"
        ][0]
        self.assertEqual(cell["n_athletes"], N_DB + N_WR - 1)
        self.assertAlmostEqual(cell["rho"], 1.0)
        self.assertIsNotNone(cell["ci_low"])
        self.assertIsNotNone(cell["ci_high"])
        self.assertIsNotNone(cell["min_detectable_abs_rho"])
        self.assertEqual(cell["verdict"], verdicts.GREEN)
        self.assertIn("n = ", cell["reporting_text"])

    def test_the_flagged_drill_carries_the_note_that_it_is_not_interpretable(self):
        result = layer_a_prime.compute_a_prime_2(
            self.cells, self.position_class, self.verdicts, self.lock,
            self.outcome, 200, 20261210, 0.05,
        )
        cell = [
            item for item in result["cells"]
            if item["drill_name"] == DRILL_FLAGGED and item["draft_year"] == "2023"
        ][0]
        self.assertNotEqual(cell["verdict"], verdicts.GREEN)
        self.assertIn("not interpretable", cell["note"])

    def test_the_second_set_is_every_drill_of_the_frozen_list(self):
        result = layer_a_prime.compute_a_prime_2(
            self.cells, self.position_class, self.verdicts, self.lock,
            self.outcome, 20, 20261210, 0.05,
        )
        lock_drills = [item["drill_name"] for item in layer_a_prime.drill_lock_entries(self.lock)]
        self.assertEqual(result["second_set"]["size"], len(lock_drills))
        self.assertEqual(result["second_set"]["drills"], lock_drills)
        self.assertEqual(result["n_cells"], len(lock_drills) * len(YEARS))

    def test_the_primary_set_is_the_green_drills(self):
        result = layer_a_prime.compute_a_prime_2(
            self.cells, self.position_class, self.verdicts, self.lock,
            self.outcome, 20, 20261210, 0.05,
        )
        self.assertEqual(result["primary_set"]["drills"], [DRILL_GREEN])
        self.assertEqual(result["primary_set"]["empty"], False)

    def test_an_empty_green_set_is_reported_as_an_empty_set(self):
        all_flagged = {
            drill: dict(record, verdict=verdicts.YELLOW)
            for drill, record in self.verdicts.items()
        }
        result = layer_a_prime.compute_a_prime_2(
            self.cells, self.position_class, all_flagged, self.lock,
            self.outcome, 20, 20261210, 0.05,
        )
        self.assertEqual(result["primary_set"]["empty"], True)
        self.assertEqual(result["primary_set"]["drills"], [])
        self.assertIn("itself a reported result", result["primary_set"]["note"])
        # the linkage is computed anyway, on the exhaustive set
        self.assertGreater(result["n_cells_with_an_estimate"], 0)

    def test_the_prospects_without_an_on_field_play_are_left_out(self):
        records = layer_a_prime.cell_records(
            self.cells, self.position_class, DRILL_GREEN, "2023", self.outcome
        )
        identifiers = [item["nfl_id"] for item in records]
        for nfl_id in NO_ON_FIELD:
            self.assertNotIn(nfl_id, identifiers)
        self.assertEqual(len(identifiers), N_DB + N_WR - 1)


# --- the run and the isolation ----------------------------------------------------


class RunTest(LayerAPrimeTestCase):
    def test_the_run_writes_the_result_file(self):
        folder = self.fixture()
        out = os.path.join(self.directory, "out")
        code = layer_a_prime.main(
            ["--data-dir", folder, "--out-dir", out, "--n-bootstrap", "20"]
        )
        self.assertEqual(code, 0)
        path = os.path.join(out, layer_a_prime.RESULT_NAME)
        self.assertTrue(os.path.exists(path))
        import json
        with open(path, encoding="utf-8") as handle:
            result = json.load(handle)
        self.assertEqual(result["layer"], "A_prime")
        self.assertIn("A_prime_1", result)
        self.assertIn("A_prime_2", result)

    def test_the_run_refuses_a_folder_without_the_files(self):
        code = layer_a_prime.main(["--data-dir", self.directory, "--n-bootstrap", "20"])
        self.assertEqual(code, 2)


class VerdictParityTest(LayerAPrimeTestCase):
    """The verdicts of Layer A' have to be the verdicts of Layer A."""

    def test_the_verdicts_are_the_ones_layer_a_writes(self):
        from layer_a import run_layer_a
        folder = self.fixture()
        out = os.path.join(self.directory, "layer_a")
        code = run_layer_a.main(
            ["--data-dir", folder, "--out-dir", out, "--n-bootstrap", "40"]
        )
        self.assertEqual(code, 0)
        with open(os.path.join(out, "layer_a_cells.csv"), encoding="utf-8") as handle:
            expected = {}
            for row in csv.DictReader(handle):
                expected.setdefault(row["drill_name"], row["verdict"])
        self.assertTrue(expected)

        files = layer_a_prime.data_files(folder)
        attempts, _counters = layer_a_prime.features.load_attempts(
            files["combine_tracking.csv"]
        )
        cells = layer_a_prime.features.build_cells(attempts)
        position_class = layer_a_prime.features.load_position_classes(
            files["combine_results.csv"]
        )
        players = layer_a_prime.features.load_players(files["players.csv"])
        classes_by_drill = layer_a_prime.features.position_classes_by_drill(
            cells, position_class
        )
        coverage = layer_a_prime.features.compute_coverage(
            cells, players, position_class, classes_by_drill
        )
        verdicts = layer_a_prime.compute_verdicts(cells, position_class, coverage, 40, 20261210)
        self.assertEqual(
            {drill: record["verdict"] for drill, record in verdicts.items()}, expected
        )


class SourceTest(LayerAPrimeTestCase):
    def source(self):
        path = os.path.join(SCRIPTS_DIR, "layer_a_prime.py")
        with open(path, encoding="utf-8") as handle:
            return handle.read()

    def test_the_source_holds_no_path_to_a_forbidden_quantity(self):
        source = self.source().lower()
        for token in FORBIDDEN_TOKENS:
            self.assertNotIn(token, source)

    def test_the_source_holds_no_hardcoded_seed_or_resample_count(self):
        source = self.source()
        self.assertNotIn("20261210", source)
        self.assertNotIn("N_BOOTSTRAP = 2000", source)

    def test_the_source_holds_no_hardcoded_drill_list(self):
        source = self.source()
        self.assertNotIn("FORTY_YARD_DASH", source)
        self.assertNotIn("BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL", source)


class IsolationTest(LayerAPrimeTestCase):
    """The leakage self-check of plan section 8.3.1, rule 1."""

    def setUp(self):
        LayerAPrimeTestCase.setUp(self)
        import check_leakage
        self.check_leakage = check_leakage

    def test_no_module_of_the_analysis_layer_names_a_game_side_file(self):
        findings, rows = self.check_leakage.check_module_isolation(SCRIPTS_DIR)
        self.assertEqual(findings, [])

    def test_the_game_side_files_are_opened_by_layer_a_prime_only(self):
        _findings, rows = self.check_leakage.check_module_isolation(SCRIPTS_DIR)
        analysis = [row for row in rows if row["kind"] == "analysis"]
        self.assertTrue(analysis)
        for row in analysis:
            if row["module"] != self.check_leakage.ISOLATION_ALLOWED_MODULE:
                self.assertEqual(row["files_named"], [])
        allowed = [
            row for row in rows
            if row["module"] == self.check_leakage.ISOLATION_ALLOWED_MODULE
        ]
        self.assertEqual(len(allowed), 1)
        self.assertTrue(allowed[0]["allowed"])
        self.assertIn("game_tracking", allowed[0]["files_named"])


if __name__ == "__main__":
    unittest.main()
