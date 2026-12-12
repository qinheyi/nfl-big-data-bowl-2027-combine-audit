"""Unit tests of the Layer A layer.

Every test runs on synthetic data written to a temporary folder. The official
files are never read for a statistic.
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
# The code lives in src/. The name is kept short so the path works whatever the
# repository calls that directory.
SCRIPTS_DIR = os.path.join(NFL_DIR, "src")
if not os.path.isdir(SCRIPTS_DIR):
    SCRIPTS_DIR = os.path.join(NFL_DIR, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from layer_a import features, run_layer_a, stats, verdicts  # noqa: E402

TRACKING_HEADER = [
    "draft_year", "event_id", "nfl_id", "entity_type", "time", "drill_type",
    "drill_name", "attempt", "x", "y", "s", "a", "dis", "dir",
]
RESULTS_HEADER = [
    "draft_year", "nfl_id", "combine_position", "combine_height", "combine_weight",
    "hand_size", "arm_length", "wing_span", "ten_yd_split", "forty", "vertical",
    "broad_jump", "three_cone", "short_shuttle", "bench_reps", "ngs_athleticism_score",
    "ngs_college_production_score", "ngs_final_score",
]
PLAYERS_HEADER = [
    "nfl_id", "display_name", "draft_year", "nfl_position", "birth_date",
    "college_name", "college_conference", "draft_round", "draft_pick_within_round",
    "draft_overall_pick",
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
]


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + "%03d" % (moment.microsecond // 1000)


def tracking_row(year, event_id, nfl_id, entity, moment, drill, attempt):
    return [
        year, event_id, nfl_id, entity, iso(moment), "TYPE", drill, attempt,
        "1.0", "2.0", "3.0", "4.0", "5.0", "6.0",
    ]


class SyntheticData(object):
    """A small Combine file set with a known shape.

    * three draft years, 12 athletes of the class DB and 4 of the class WR
    * ``DRILL_A`` is a DB drill: every DB of 2023 and 2025 takes it twice, only
      half of the DBs of 2024 take it once
    * ``DRILL_B`` is a WR drill that every WR of every year takes twice
    * ``PASS_RUSH_DROP`` is one of the two drills the host named
    """

    def __init__(self, directory):
        self.directory = directory
        self.players = []
        self.results = []
        self.tracking = []
        self.positions = {}
        self._build_players()
        self._build_tracking()
        self.tracking_path = write_csv(
            os.path.join(directory, "combine_tracking.csv"), TRACKING_HEADER, self.tracking
        )
        self.results_path = write_csv(
            os.path.join(directory, "combine_results.csv"), RESULTS_HEADER, self.results
        )
        self.players_path = write_csv(
            os.path.join(directory, "players.csv"), PLAYERS_HEADER, self.players
        )

    def _build_players(self):
        for year in ("2023", "2024", "2025"):
            for index in range(12):
                nfl_id = "db%s%02d" % (year, index)
                self.players.append([nfl_id, "Defender %s %d" % (year, index), year, "CB",
                                     "2004-01-0%d" % ((index % 9) + 1), "College", "Conference",
                                     1, index + 1, index + 1])
                self.results.append([year, nfl_id, "DB", "72.0", "200", "9.0", "32.0", "76.0",
                                     "1.6", "4.7", "35.0", "120", "NA", "NA", "NA", "NA", "NA", "NA"])
                self.positions[nfl_id] = "DB"
            for index in range(4):
                nfl_id = "wr%s%02d" % (year, index)
                self.players.append([nfl_id, "Receiver %s %d" % (year, index), year, "WR",
                                     "2004-02-0%d" % ((index % 9) + 1), "College", "Conference",
                                     2, index + 1, 40 + index])
                self.results.append([year, nfl_id, "WR", "71.0", "195", "8.5", "31.0", "74.0",
                                     "1.5", "4.5", "34.0", "118", "NA", "NA", "NA", "NA", "NA", "NA"])
                self.positions[nfl_id] = "WR"

    def _add_attempt(self, year, drill, nfl_id, attempt, event_id, start, n_frames):
        for step in range(n_frames):
            moment = start + datetime.timedelta(seconds=0.1 * step)
            self.tracking.append(
                tracking_row(year, event_id, nfl_id, "PLAYER", moment, drill, attempt)
            )

    def _build_tracking(self):
        for year in ("2023", "2024", "2025"):
            base = datetime.datetime(int(year), 3, 1, 10, 0, 0)
            for index in range(12):
                nfl_id = "db%s%02d" % (year, index)
                if year == "2024" and index >= 6:
                    continue
                event_id = "evt_%s_DRILL_A" % year
                frames = 2 + (index % 3)
                if year == "2025":
                    frames += 2
                # the half of the DBs of 2024 that take the drill take it once
                attempts = (1,) if year == "2024" else (1, 2)
                for attempt in attempts:
                    start = base + datetime.timedelta(seconds=index * 2 + attempt)
                    self._add_attempt(year, "DRILL_A", nfl_id, attempt, event_id, start, frames)
            for index in range(4):
                nfl_id = "wr%s%02d" % (year, index)
                event_id = "evt_%s_DRILL_B" % year
                for attempt in (1, 2):
                    start = base + datetime.timedelta(seconds=100 + index * 2 + attempt)
                    self._add_attempt(year, "DRILL_B", nfl_id, attempt, event_id, start, 3)
            nfl_id = "db%s00" % year
            event_id = "evt_%s_PASS_RUSH_DROP" % year
            start = base + datetime.timedelta(seconds=200)
            self._add_attempt(year, "PASS_RUSH_DROP", nfl_id, 1, event_id, start, 4)


class LayerATestCase(unittest.TestCase):
    """Base class with a temporary folder."""

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.directory = self._temporary.name


# --- D2, the attempt key ------------------------------------------------------


class AttemptKeyTest(LayerATestCase):
    def test_event_id_is_part_of_the_attempt_key(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        data = SyntheticData(directory)
        rows = [
            tracking_row("2023", "evt_one", "p1", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 0), "DRILL_A", 1),
            tracking_row("2023", "evt_two", "p1", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 1), "DRILL_A", 1),
        ]
        path = write_csv(os.path.join(directory, "two_events.csv"), TRACKING_HEADER, rows)
        with_event, counters = features.load_attempts(path, include_event=True)
        without_event, counters_without = features.load_attempts(path, include_event=False)
        self.assertEqual(len(with_event), 2)
        self.assertEqual(len(without_event), 1)
        self.assertEqual(counters_without["attempts_without_event"], 1)
        del data

    def test_the_synthetic_file_has_more_attempts_with_the_event_id(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        rows = [
            tracking_row("2023", "evt_one", "p1", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 0), "DRILL_A", 1),
            tracking_row("2023", "evt_one", "p1", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 1), "DRILL_A", 1),
            tracking_row("2023", "evt_two", "p1", "PLAYER",
                         datetime.datetime(2023, 3, 1, 11, 0, 0), "DRILL_A", 1),
        ]
        path = write_csv(os.path.join(directory, "two_events.csv"), TRACKING_HEADER, rows)
        with_event, counters = features.load_attempts(path, include_event=True)
        without_event, _counters = features.load_attempts(path, include_event=False)
        self.assertEqual(len(with_event), 2)
        self.assertEqual(len(without_event), 1)
        self.assertEqual(counters["attempts"], 2)
        self.assertEqual(counters["attempts_without_event"], 1)


# --- D3, the duration ---------------------------------------------------------


class DurationTest(LayerATestCase):
    def test_timestamps_are_parsed_before_they_are_subtracted(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        start = datetime.datetime(2025, 3, 2, 23, 59, 59, 900000)
        end = datetime.datetime(2025, 3, 3, 0, 0, 1, 900000)
        rows = [
            tracking_row("2025", "evt", "p1", "PLAYER", start, "DRILL_A", 1),
            tracking_row("2025", "evt", "p1", "PLAYER", end, "DRILL_A", 1),
        ]
        path = write_csv(os.path.join(directory, "midnight.csv"), TRACKING_HEADER, rows)
        attempts, _ = features.load_attempts(path)
        duration = list(attempts.values())[0]["duration_player_only_s"]
        self.assertAlmostEqual(duration, 2.0, places=6)
        # the same two timestamps cannot be read as numbers, so a subtraction of
        # the raw strings is not the duration.
        with self.assertRaises(ValueError):
            float(iso(start))

    def test_player_only_and_combined_durations_differ_when_a_ball_is_carried(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        base = datetime.datetime(2025, 3, 2, 10, 0, 0)
        rows = [
            tracking_row("2025", "evt", "p1", "PLAYER", base, "DRILL_A", 1),
            tracking_row("2025", "evt", "p1", "PLAYER",
                         base + datetime.timedelta(seconds=1.0), "DRILL_A", 1),
            tracking_row("2025", "evt", "p1", "BALL",
                         base + datetime.timedelta(seconds=3.0), "DRILL_A", 1),
        ]
        path = write_csv(os.path.join(directory, "ball.csv"), TRACKING_HEADER, rows)
        attempts, _ = features.load_attempts(path)
        attempt = list(attempts.values())[0]
        self.assertAlmostEqual(attempt["duration_player_only_s"], 1.0, places=6)
        self.assertAlmostEqual(attempt["duration_combined_s"], 3.0, places=6)
        self.assertTrue(attempt["has_ball"])
        self.assertEqual(attempt["n_ball_frames"], 1)
        self.assertEqual(attempt["n_player_frames"], 2)


# --- D5, the athlete metric ---------------------------------------------------


class AthleteMetricTest(LayerATestCase):
    def test_the_metric_is_the_median_of_the_attempt_durations(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        data = SyntheticData(directory)
        attempts, _ = features.load_attempts(data.tracking_path)
        cells = features.build_cells(attempts)
        cell = cells[("DRILL_A", "2023")]
        record = cell["athletes"]["db202300"]
        self.assertEqual(record["n_attempts"], 2)
        self.assertEqual(len(record["durations_player_only_s"]), 2)
        expected = stats.percentile(record["durations_player_only_s"], 0.5)
        self.assertAlmostEqual(record["m"], expected, places=9)
        # a single attempt gives that attempt's duration
        cell_2024 = cells[("DRILL_A", "2024")]
        single = cell_2024["athletes"]["db202400"]
        self.assertEqual(single["n_attempts"], 1)
        self.assertAlmostEqual(single["m"], single["durations_player_only_s"][0], places=9)


# --- D8, coverage -------------------------------------------------------------


class CoverageTest(LayerATestCase):
    def test_the_denominator_is_the_eligible_athletes_of_the_year(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        data = SyntheticData(directory)
        attempts, _ = features.load_attempts(data.tracking_path)
        cells = features.build_cells(attempts)
        players = features.load_players(data.players_path)
        classes = features.load_position_classes(data.results_path)
        by_drill = features.position_classes_by_drill(cells, classes)
        coverage = features.compute_coverage(cells, players, classes, by_drill)

        drill_a = coverage["DRILL_A"]
        # every DB of a year is eligible for the DB drill, so the denominator is
        # the number of DBs of that year and not the number of participants.
        self.assertEqual(drill_a["2023"]["eligible"], 12)
        self.assertEqual(drill_a["2023"]["participants"], 12)
        self.assertAlmostEqual(drill_a["2023"]["coverage"], 1.0, places=9)
        # half of the DBs of 2024 took the drill, the denominator stays the whole
        # eligible population of the year.
        self.assertEqual(drill_a["2024"]["eligible"], 12)
        self.assertEqual(drill_a["2024"]["participants"], 6)
        self.assertAlmostEqual(drill_a["2024"]["coverage"], 0.5, places=9)
        # the eligible position class does not change with the year
        self.assertEqual(by_drill["DRILL_A"], set(["DB"]))

    def test_a_year_without_participants_has_a_coverage_of_zero(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        data = SyntheticData(directory)
        attempts, _ = features.load_attempts(data.tracking_path)
        cells = features.build_cells(attempts)
        players = features.load_players(data.players_path)
        classes = features.load_position_classes(data.results_path)
        by_drill = features.position_classes_by_drill(cells, classes)
        coverage = features.compute_coverage(cells, players, classes, by_drill)
        # PASS_RUSH_DROP only holds one athlete of every year
        self.assertEqual(coverage["PASS_RUSH_DROP"]["2023"]["participants"], 1)
        self.assertEqual(coverage["PASS_RUSH_DROP"]["2023"]["eligible"], 12)
        self.assertLess(coverage["PASS_RUSH_DROP"]["2023"]["coverage"], 0.1)


# --- D9, the statistics -------------------------------------------------------


class StatisticTest(LayerATestCase):
    def test_spearman_on_a_hand_computable_sample(self):
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, places=9)
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0, places=9)
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [1, 3, 2, 4]), 0.8, places=9)
        self.assertAlmostEqual(
            stats.spearman([10, 20, 30], [10, 20, 30]), 1.0, places=9
        )

    def test_spearman_handles_ties(self):
        value = stats.spearman([1, 2, 2, 3], [1, 2, 2, 3])
        self.assertAlmostEqual(value, 1.0, places=9)

    def test_class_mean_shift_on_a_hand_computable_sample(self):
        y1 = [1.0, 2.0, 3.0, 4.0]
        y2 = [3.0, 4.0, 5.0, 6.0]
        variance = 5.0 / 3.0
        expected = 2.0 / (variance ** 0.5)
        self.assertAlmostEqual(stats.class_mean_shift(y1, y2), expected, places=9)
        self.assertAlmostEqual(stats.pooled_sd(y1, y2), variance ** 0.5, places=9)

    def test_log_variance_ratio_on_a_hand_computable_sample(self):
        y1 = [1.0, 2.0, 3.0, 4.0]
        y2 = [2.0, 4.0, 6.0, 8.0]
        import math

        # the sample variance of the first list is 5/3, of the second 20/3
        expected = (20.0 / 3.0) / (5.0 / 3.0)
        self.assertAlmostEqual(stats.log_variance_ratio(y1, y2), math.log(expected), places=9)

    def test_the_auxiliary_scale_of_two_years_uses_the_pooled_ranks(self):
        # the auxiliary scale: the correlation of the pooled ranks with the year
        # label. It cannot reach 1, which is why the rules use the rank-biserial
        # correlation instead.
        rho = stats.rank_correlation_across_years([1.0, 2.0], [3.0, 4.0])
        self.assertAlmostEqual(rho, 2.0 / (5.0 ** 0.5), places=9)
        rho = stats.rank_correlation_across_years([3.0, 4.0], [1.0, 2.0])
        self.assertAlmostEqual(rho, -2.0 / (5.0 ** 0.5), places=9)
        self.assertIsNone(stats.rank_correlation_across_years([1.0], [2.0, 3.0]))

    def test_the_rank_biserial_correlation_on_a_hand_computable_sample(self):
        # every athlete of the second year beats every athlete of the first
        self.assertAlmostEqual(stats.rank_separation_r([1.0, 2.0], [3.0, 4.0]), 1.0, places=9)
        self.assertAlmostEqual(stats.rank_separation_r([3.0, 4.0], [1.0, 2.0]), -1.0, places=9)
        # the two groups hold the same values: every pair is a tie, so U is half
        # of the pairs and the correlation is zero
        self.assertAlmostEqual(stats.rank_separation_r([1.0, 2.0], [1.0, 2.0]), 0.0, places=9)
        # three of the four pairs go to the second year, so r = 2 * 3 / 4 - 1
        self.assertAlmostEqual(stats.rank_separation_r([1.0, 3.0], [2.0, 4.0]), 0.5, places=9)
        # a pair of identical groups is a perfect separation as well
        self.assertAlmostEqual(stats.rank_separation_r([1.0, 1.0], [2.0, 2.0]), 1.0, places=9)
        # one athlete in one of the years is not enough
        self.assertIsNone(stats.rank_separation_r([1.0], [2.0, 2.0]))

    def test_the_rank_biserial_correlation_counts_a_tie_as_half_a_pair(self):
        # the pairs of [1, 3] and [2, 3]: the second year beats 1, loses against
        # 3, beats 1 and ties 3, so U = 1 + 1 + 0.5 = 2.5 of 4 pairs and
        # r = 2 * 2.5 / 4 - 1 = 0.25
        u = stats.mann_whitney_u([1.0, 3.0], [2.0, 3.0])
        self.assertAlmostEqual(u, 2.5, places=9)
        self.assertAlmostEqual(stats.rank_separation_r([1.0, 3.0], [2.0, 3.0]), 0.25, places=9)
        # the tie of the two threes takes the average rank 3.5
        ranks = stats.average_ranks([1.0, 3.0, 2.0, 3.0])
        self.assertEqual(ranks[1], 3.5)
        self.assertEqual(ranks[3], 3.5)

    def test_the_mann_whitney_p_value_is_the_normal_approximation(self):
        # a perfectly separated pair of groups of ten is far from the null
        first = [float(index) for index in range(10)]
        second = [float(index) + 100 for index in range(10)]
        p_value = stats.mann_whitney_p_value(first, second)
        self.assertIsNotNone(p_value)
        self.assertLess(p_value, 0.001)
        # the same values in both groups give the largest possible p value
        self.assertAlmostEqual(stats.mann_whitney_p_value(first, first), 1.0, places=9)
        self.assertIsNone(stats.mann_whitney_p_value([1.0], [2.0, 3.0]))

    def test_the_rank_threshold_follows_the_two_standard_deviation_limits(self):
        # r = 2 * Phi(d / sqrt(2)) - 1 for two equal samples whose means differ
        # by d standard deviations. The rule of the plan uses r = 0.10, which
        # sits between the 0.15 and the 0.30 standard deviation limits of the
        # class mean shift.
        from statistics import NormalDist

        normal = NormalDist()
        for delta, expected in ((0.15, 0.0845), (0.30, 0.1681)):
            r = 2.0 * normal.cdf(delta / (2.0 ** 0.5)) - 1.0
            self.assertAlmostEqual(r, expected, places=3)
        # the rounded figures the plan quotes
        self.assertAlmostEqual(
            2.0 * normal.cdf(0.15 / (2.0 ** 0.5)) - 1.0, 0.085, places=2
        )
        self.assertAlmostEqual(
            2.0 * normal.cdf(0.30 / (2.0 ** 0.5)) - 1.0, 0.168, places=2
        )
        # the threshold of the rule and the standard deviation it stands for
        self.assertAlmostEqual(verdicts.THRESHOLDS["rank_separation_yellow"], 0.10, places=9)
        delta_at_threshold = (2.0 ** 0.5) * normal.inv_cdf(
            (1.0 + verdicts.THRESHOLDS["rank_separation_yellow"]) / 2.0
        )
        self.assertTrue(0.15 < delta_at_threshold < 0.30, delta_at_threshold)
        self.assertAlmostEqual(delta_at_threshold, 0.1777, places=3)

    def test_a_statistic_that_cannot_be_computed_is_none(self):
        self.assertIsNone(stats.class_mean_shift([1.0], [2.0]))
        self.assertIsNone(stats.log_variance_ratio([1.0, 2.0], [3.0]))
        self.assertIsNone(stats.spearman([1.0], [2.0]))


# --- D10, the resampling ------------------------------------------------------


class BootstrapTest(LayerATestCase):
    def _records(self, name, values, other=None):
        if other is None:
            other = values
        return {
            "name": name,
            "y1": [{"nfl_id": "%s-%d" % (name, index), "m": value}
                   for index, value in enumerate(values)],
            "y2": [{"nfl_id": "%s-%d" % (name, index), "m": value}
                   for index, value in enumerate(other)],
        }

    def test_the_same_seed_gives_the_same_result(self):
        records = [self._records("DB", [1.0, 2.0, 3.0, 4.0, 5.0])]
        first = stats.bootstrap_classes(records, n_boot=200, seed=1234)
        second = stats.bootstrap_classes(records, n_boot=200, seed=1234)
        self.assertEqual(first["DB"]["shift"], second["DB"]["shift"])

    def test_another_seed_gives_another_result(self):
        records = [self._records("DB", [1.0, 2.0, 3.0, 4.0, 5.0])]
        first = stats.bootstrap_classes(records, n_boot=200, seed=1234)
        second = stats.bootstrap_classes(records, n_boot=200, seed=4321)
        self.assertNotEqual(first["DB"]["shift"], second["DB"]["shift"])

    def test_the_resampling_stays_inside_its_position_class(self):
        # the class is resampled inside itself: a second class, drawn after it,
        # does not change a single resample of the first one. If the classes
        # were pooled, the first class would take the values of the second.
        alone = [self._records("DB", [1.0, 1.2, 1.4, 1.6], [2.0, 2.2, 2.4, 2.6])]
        together = [
            self._records("DB", [1.0, 1.2, 1.4, 1.6], [2.0, 2.2, 2.4, 2.6]),
            self._records("WR", [100.0, 200.0, 300.0, 400.0], [200.0, 400.0, 600.0, 800.0]),
        ]
        first = stats.bootstrap_classes(alone, n_boot=200, seed=7)
        second = stats.bootstrap_classes(together, n_boot=200, seed=7)
        self.assertEqual(first["DB"]["shift"], second["DB"]["shift"])
        self.assertEqual(first["DB"]["log_vr"], second["DB"]["log_vr"])
        self.assertIn("WR", second)

    def test_a_resample_only_holds_values_of_its_population(self):
        import random

        population = [1.0, 2.0, 3.0]
        sample = stats.resample(population, random.Random(1))
        self.assertEqual(len(sample), len(population))
        for value in sample:
            self.assertIn(value, population)

    def test_the_interval_is_the_percentile_interval(self):
        records = [self._records("DB", [1.0, 2.0, 3.0, 4.0, 5.0, 6.0])]
        result = stats.bootstrap_classes(records, n_boot=500, seed=11)
        replicates = [value for value in result["DB"]["shift"] if value is not None]
        summary = stats.summarize_bootstrap(
            stats.class_mean_shift([1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
                                   [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]),
            replicates,
        )
        self.assertAlmostEqual(summary["ci_low"], stats.percentile(replicates, 0.025), places=9)
        self.assertAlmostEqual(summary["ci_high"], stats.percentile(replicates, 0.975), places=9)

    def test_holm_bonferroni_sorts_the_family_and_stops_at_the_first_failure(self):
        decisions = stats.holm_bonferroni({"a": 0.001, "b": 0.02, "c": 0.6}, alpha=0.05)
        self.assertTrue(decisions["a"]["reject"])
        self.assertTrue(decisions["b"]["reject"])
        self.assertFalse(decisions["c"]["reject"])
        self.assertAlmostEqual(decisions["a"]["threshold"], 0.05 / 3.0, places=9)
        self.assertAlmostEqual(decisions["b"]["threshold"], 0.05 / 2.0, places=9)
        self.assertAlmostEqual(decisions["c"]["threshold"], 0.05, places=9)


# --- D11, the censoring --------------------------------------------------------


class CensoringTest(LayerATestCase):
    def test_the_p95_branch_flags_a_year_whose_upper_tail_is_cut(self):
        flag, reason = stats.p95_censoring_flag(3.0, [10.0, 10.0])
        self.assertTrue(flag)
        self.assertIn("p95", reason)

    def test_the_p95_branch_does_not_flag_a_year_in_line_with_the_others(self):
        flag, _reason = stats.p95_censoring_flag(10.0, [10.0, 10.0])
        self.assertFalse(flag)

    def test_the_p95_branch_needs_two_comparison_years(self):
        flag, reason = stats.p95_censoring_flag(1.0, [10.0])
        self.assertIsNone(flag)
        self.assertIn("comparison years", reason)

    def test_the_change_point_branch_finds_a_hard_ceiling(self):
        scan = stats.changepoint_scan([1.0, 1.0, 1.0, 1.0, 1.0, 5.0, 10.0])
        self.assertTrue(scan["flag"])
        self.assertGreater(scan["gap_ratio"], 0.15)
        self.assertGreaterEqual(scan["mass_above"], 0.05)

    def test_the_change_point_branch_does_not_flag_an_even_distribution(self):
        scan = stats.changepoint_scan([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
        self.assertFalse(scan["flag"])

    def test_a_distribution_without_a_range_has_no_change_point(self):
        scan = stats.changepoint_scan([2.0, 2.0, 2.0])
        self.assertFalse(scan["flag"])
        self.assertIn("zero range", scan["reason"])

    def test_the_change_point_branch_reads_the_upper_tail_only(self):
        # the shape of the real SHORT_SHUTTLE cell of 2023: one short attempt
        # and a continuous body above it. The largest gap of the distribution
        # is under the body, so there is no ceiling and no flag.
        values = [3.0] + [round(4.4 + 0.0375 * index, 4) for index in range(64)]
        scan = stats.changepoint_scan(values)
        self.assertFalse(scan["flag"])
        self.assertLess(scan["mass_above"], 0.5)

    def test_the_change_point_branch_still_finds_a_ceiling_in_the_upper_tail(self):
        # a body up to 10.0 and a pile up at 12.0: the ceiling is at the top
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] * 4 + [12.0] * 40
        scan = stats.changepoint_scan(values)
        self.assertTrue(scan["flag"])
        self.assertGreater(scan["gap_ratio"], 0.15)

    def test_the_change_point_branch_does_not_flag_a_long_tail(self):
        # one long attempt: the tail is long, not cut
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] * 4 + [100.0]
        scan = stats.changepoint_scan(values)
        self.assertFalse(scan["flag"])

    def test_the_change_point_branch_is_not_evaluated_below_the_floor(self):
        # a cell that holds fewer than ten athletes carries no statistic of
        # the layer and cannot establish a ceiling
        scan = stats.changepoint_scan([11.2, 12.3, 12.7], n_athletes=3, min_athletes=10)
        self.assertIsNone(scan["flag"])
        self.assertIn("fewer than 10 athletes", scan["reason"])
        # the same cell with the floor met is scanned
        scan = stats.changepoint_scan([11.2, 12.3, 12.7], n_athletes=10, min_athletes=10)
        self.assertIsNotNone(scan["flag"])


# --- D12, the detection limit --------------------------------------------------


class DetectionLimitTest(LayerATestCase):
    def test_the_limit_has_the_expected_magnitude(self):
        limit = stats.min_detectable_shift(100, 100, 1.0)
        expected = (1.959963984540054 + 0.8416212335729143) * (0.02 ** 0.5)
        self.assertAlmostEqual(limit, expected, places=9)
        # a hundred athletes per year and a standard deviation of one second
        # give a limit of about four tenths of a standard deviation
        self.assertTrue(0.35 < limit < 0.45)

    def test_more_athletes_give_a_smaller_limit(self):
        small = stats.min_detectable_shift(20, 20, 1.0)
        large = stats.min_detectable_shift(200, 200, 1.0)
        self.assertLess(large, small)
        self.assertAlmostEqual(large / small, (20.0 / 200.0) ** 0.5, places=6)

    def test_a_larger_variance_gives_a_larger_limit(self):
        small = stats.min_detectable_shift(50, 50, 0.5)
        large = stats.min_detectable_shift(50, 50, 2.0)
        self.assertAlmostEqual(large / small, 4.0, places=9)

    def test_a_class_without_two_athletes_has_no_limit(self):
        self.assertIsNone(stats.min_detectable_shift(1, 50, 1.0))


# --- section 5.2, the verdict rules ---------------------------------------------


def base_verdict_result(drill="DRILL_A"):
    """A drill in which nothing fires: the oracle state of every rule."""
    return {
        "drill": drill,
        "coverage": {
            year: {"coverage": 1.0, "participants": 12, "eligible": 12, "reason": None}
            for year in ("2023", "2024", "2025")
        },
        "censoring": {
            year: {
                "p95_flag": False,
                "p95_reason": "",
                "changepoint_flag": False,
                "changepoint_reason": "",
            }
            for year in ("2023", "2024", "2025")
        },
        "single_attempt_share": {year: 0.0 for year in ("2023", "2024", "2025")},
        "shift_classes": [],
        "variance_classes": [],
        "rank_classes": [],
        "holm": {"shift": {"reject": False}, "log_vr": {"reject": False},
                 "rank": {"reject": False}},
    }


class VerdictTest(LayerATestCase):
    def _base_result(self, drill="DRILL_A"):
        return base_verdict_result(drill)

    def test_a_clean_drill_is_green(self):
        verdict, _reasons = verdicts.evaluate_drill(self._base_result())
        self.assertEqual(verdict, verdicts.GREEN)

    def test_a_host_named_drill_is_red_whatever_the_numbers_say(self):
        result = self._base_result(drill="PASS_RUSH_DROP")
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.RED)
        self.assertTrue(any(reason["rule"] == "d" for reason in reasons))

    def test_a_low_coverage_is_red(self):
        result = self._base_result()
        result["coverage"]["2024"]["coverage"] = 0.2
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.RED)
        self.assertTrue(any(reason["rule"] == "a" and reason["level"] == verdicts.RED
                            for reason in reasons))

    def test_a_coverage_close_to_the_others_is_yellow(self):
        result = self._base_result()
        result["coverage"]["2024"]["coverage"] = 0.7
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)
        self.assertTrue(any(reason["rule"] == "a" and reason["level"] == verdicts.YELLOW
                            for reason in reasons))

    def test_a_censored_year_is_red(self):
        result = self._base_result()
        result["censoring"]["2024"]["p95_flag"] = True
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.RED)
        self.assertTrue(any(reason["rule"] == "b" for reason in reasons))

    def test_a_large_shift_in_two_classes_is_red(self):
        result = self._base_result()
        result["shift_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.45, "ci": (0.30, 0.60)},
            {"class": "WR", "eligible": True, "estimate": 0.35, "ci": (0.20, 0.50)},
        ]
        result["holm"] = {"shift": {"reject": True}, "log_vr": {"reject": False}}
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.RED)
        self.assertTrue(any(reason["rule"] == "c" for reason in reasons))

    def test_a_large_shift_in_one_class_only_is_yellow(self):
        result = self._base_result()
        result["shift_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.45, "ci": (0.30, 0.60)},
        ]
        result["holm"] = {"shift": {"reject": True}, "log_vr": {"reject": False}}
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)

    def test_a_class_kept_out_of_the_rules_does_not_raise_a_verdict(self):
        result = self._base_result()
        result["shift_classes"] = [
            {"class": "DB", "eligible": False, "estimate": 0.90, "ci": (0.80, 1.00)},
        ]
        result["holm"] = {"shift": {"reject": True}, "log_vr": {"reject": False}}
        verdict, _reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)

    def test_a_large_variance_ratio_is_yellow(self):
        result = self._base_result()
        result["variance_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.35, "ci": (0.10, 0.60)},
        ]
        result["holm"] = {"shift": {"reject": False}, "log_vr": {"reject": True}}
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)
        self.assertTrue(any(reason["rule"] == "variance" for reason in reasons))

    def test_a_rank_separation_is_yellow(self):
        result = self._base_result()
        result["rank_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.25, "ci": None, "p_value": 0.01},
        ]
        result["holm"] = {"shift": {"reject": False}, "log_vr": {"reject": False},
                          "rank": {"reject": True}}
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)
        self.assertTrue(any(reason["rule"] == "rank" for reason in reasons))

    def test_a_rank_separation_without_the_family_correction_stays_green(self):
        result = self._base_result()
        result["rank_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.25, "ci": None, "p_value": 0.01},
        ]
        result["holm"] = {"shift": {"reject": False}, "log_vr": {"reject": False},
                          "rank": {"reject": False}}
        verdict, _reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)

    def test_a_rank_separation_below_the_limit_stays_green(self):
        result = self._base_result()
        result["rank_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.05, "ci": None, "p_value": 0.01},
        ]
        result["holm"] = {"shift": {"reject": False}, "log_vr": {"reject": False},
                          "rank": {"reject": True}}
        verdict, _reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)

    def test_many_single_attempt_athletes_are_yellow(self):
        result = self._base_result()
        result["single_attempt_share"]["2024"] = 0.75
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)
        self.assertTrue(any(reason["rule"] == "attempts" for reason in reasons))

    def test_red_wins_over_yellow(self):
        result = self._base_result()
        result["single_attempt_share"]["2024"] = 0.75
        result["censoring"]["2023"]["p95_flag"] = True
        verdict, _reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.RED)


class VerdictFamilyTest(LayerATestCase):
    """The family of the family correction and the class that carries a rule."""

    @staticmethod
    def _summary(estimate, ci, p_value):
        return {
            "estimate": estimate,
            "ci": ci,
            "ci_low": ci[0] if ci else None,
            "ci_high": ci[1] if ci else None,
            "p_value": p_value,
            "bootstrap_se": 0.1,
        }

    @staticmethod
    def _drill_result(drill, classes):
        """One drill, one year pair, the given classes with their shift."""
        pair_classes = {}
        for name, (estimate, ci, p_value) in classes.items():
            pair_classes[name] = {
                "class": name,
                "eligible": True,
                "excluded_reason": None,
                "n_y1": 20,
                "n_y2": 20,
                "shift": VerdictFamilyTest._summary(estimate, ci, p_value),
                "log_vr": VerdictFamilyTest._summary(estimate, ci, p_value),
                "rank": VerdictFamilyTest._summary(estimate, ci, p_value),
                "detection_limit_sd": 0.2,
                "detection_limit_s": 0.2,
                "pooled_sd_s": 1.0,
            }
        return {
            "drill": drill,
            "class_table": {},
            "pairs": [
                {
                    "pair": "2023-2024",
                    "y1": "2023",
                    "y2": "2024",
                    "classes": pair_classes,
                    "n_classes": len(pair_classes),
                    "n_usable_classes": len(pair_classes),
                    "status": "ok",
                    "reason": None,
                    "excluded": [],
                }
            ],
        }

    def test_the_family_is_one_family_over_drill_and_metric(self):
        # three drills and three metrics: nine tests in one family, so the
        # smallest p value is compared against alpha / 9 and not alpha / 3
        results = [
            self._drill_result("DRILL_A", {"DB": (0.40, (0.30, 0.50), 0.001)}),
            self._drill_result("DRILL_B", {"DB": (0.40, (0.30, 0.50), 0.002)}),
            self._drill_result("DRILL_C", {"DB": (0.40, (0.30, 0.50), 0.003)}),
        ]
        decisions, p_values, family_size = run_layer_a.family_decisions(results)
        self.assertEqual(family_size, 9)
        self.assertEqual(len([v for v in p_values.values() if v is not None]), 9)
        smallest = decisions["shift|DRILL_A"]
        self.assertAlmostEqual(smallest["threshold"], 0.05 / 9.0, places=9)
        # the last of the family is compared against alpha
        self.assertAlmostEqual(decisions["rank|DRILL_C"]["threshold"], 0.05, places=9)

    def test_the_test_of_a_drill_comes_from_the_class_that_carries_the_rule(self):
        # the class with the largest effect has an interval that crosses zero,
        # so it carries no evidence and must not veto the two classes that do
        result = self._drill_result(
            "DRILL_A",
            {
                "DB": (0.45, (-0.05, 0.95), 0.060),
                "WR": (0.35, (0.20, 0.50), 0.001),
                "TE": (0.32, (0.18, 0.46), 0.002),
            },
        )
        record = run_layer_a.rule_shift(result)
        self.assertEqual(record["class"], "WR")
        self.assertAlmostEqual(record["p_value"], 0.001, places=9)
        self.assertEqual(record["pair"], "2023-2024")

    def test_a_drill_without_a_carrying_class_is_not_in_the_family(self):
        # every class has an interval that crosses zero: nothing carries the
        # shift, so the drill is not part of the family of that metric
        result = self._drill_result("DRILL_A", {"DB": (0.45, (-0.05, 0.95), 0.060)})
        self.assertIsNone(run_layer_a.rule_shift(result))
        _decisions, p_values, _size = run_layer_a.family_decisions([result])
        self.assertIsNone(p_values["shift|DRILL_A"])

    def test_the_reason_of_a_non_rejected_effect_is_reported(self):
        # an effect that crosses its threshold and whose interval excludes zero
        # but that the family correction does not reject is reported as green,
        # so that "checked and inconclusive" is not the same as "not checked"
        result = base_verdict_result()
        result["variance_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.35, "ci": (0.10, 0.60),
             "p_value": 0.01}
        ]
        result["rank_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.25, "ci": None,
             "p_value": 0.01}
        ]
        result["shift_classes"] = [
            {"class": "DB", "eligible": True, "estimate": 0.20, "ci": (0.10, 0.30),
             "p_value": 0.01}
        ]
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)
        green = [reason for reason in reasons if reason["level"] == verdicts.GREEN]
        for rule in ("variance", "rank", "shift"):
            self.assertTrue(any(reason["rule"] == rule for reason in green), rule)


class ProtocolRuleTest(LayerATestCase):
    """The yellow condition of section 5.2 on the official written protocol."""

    def test_the_drill_lock_file_carries_the_protocol_of_every_drill(self):
        self.assertEqual(len(verdicts.PROTOCOL_BY_DRILL), 56)
        known = [name for name, value in verdicts.PROTOCOL_BY_DRILL.items()
                 if value == "known"]
        self.assertEqual(sorted(known), [
            "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
            "FORTY_YARD_DASH",
            "SHORT_SHUTTLE",
            "THREE_CONE_DRILL",
        ])

    def test_a_drill_without_an_official_protocol_is_yellow(self):
        result = base_verdict_result(drill="GAUNTLET_DRILL")
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.YELLOW)
        self.assertTrue(any(reason["rule"] == "protocol" for reason in reasons))

    def test_a_drill_with_an_official_protocol_is_not_yellow_for_it(self):
        result = base_verdict_result(drill="FORTY_YARD_DASH")
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)
        self.assertFalse(any(reason["rule"] == "protocol" and
                             reason["level"] == verdicts.YELLOW for reason in reasons))

    def test_a_drill_that_is_not_in_the_lock_file_is_not_evaluated(self):
        result = base_verdict_result(drill="DRILL_A")
        verdict, reasons = verdicts.evaluate_drill(result)
        self.assertEqual(verdict, verdicts.GREEN)
        protocol = [reason for reason in reasons if reason["rule"] == "protocol"]
        self.assertEqual(len(protocol), 1)
        self.assertEqual(protocol[0]["level"], verdicts.GREEN)
        self.assertIn("n/a", protocol[0]["text"])


class MixedPositionClassTest(LayerATestCase):

    def _build(self, directory):
        players = []
        results = []
        tracking = []
        for year in ("2023", "2024", "2025"):
            for prefix, position in (("mixdb", "DB"), ("mixwr", "WR")):
                for index in range(12):
                    nfl_id = "%s%s%02d" % (prefix, year, index)
                    players.append([nfl_id, "Athlete %s" % nfl_id, year, "CB",
                                    "2004-01-01", "College", "Conference", 1, index + 1, index + 1])
                    results.append([year, nfl_id, position, "72.0", "200", "9.0", "32.0", "76.0",
                                     "1.6", "4.7", "35.0", "120", "NA", "NA", "NA", "NA", "NA", "NA"])
                    frames = (6 + index % 3) if year in ("2023", "2024") else (16 + index % 3)
                    base = datetime.datetime(int(year), 3, 1, 10, 0, 0) + datetime.timedelta(
                        seconds=index * 2 + (0 if position == "DB" else 50)
                    )
                    for attempt in (1, 2):
                        for step in range(frames):
                            tracking.append(
                                tracking_row(
                                    year, "evt_%s_MIXED" % year, nfl_id, "PLAYER",
                                    base + datetime.timedelta(seconds=0.1 * step + attempt),
                                    "MIXED_DRILL", attempt,
                                )
                            )
        write_csv(os.path.join(directory, "combine_tracking.csv"), TRACKING_HEADER, tracking)
        write_csv(os.path.join(directory, "combine_results.csv"), RESULTS_HEADER, results)
        write_csv(os.path.join(directory, "players.csv"), PLAYERS_HEADER, players)

    def test_a_year_pair_with_two_position_classes_carries_the_statistics(self):
        directory = os.path.join(self.directory, "data")
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(directory)
        os.makedirs(out_dir)
        self._build(directory)
        code = run_layer_a.main([
            "--data-dir", directory,
            "--out-dir", out_dir,
            "--seed", "31",
            "--n-bootstrap", "300",
        ])
        self.assertEqual(code, 0)
        with open(os.path.join(out_dir, run_layer_a.CELLS_NAME), encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        row = [item for item in rows if item["drill_name"] == "MIXED_DRILL"][0]
        # the shift of 2025 against 2023 is far above the limit in both classes
        self.assertNotEqual(row["class_mean_shift_sd"], "")
        self.assertGreaterEqual(abs(float(row["class_mean_shift_sd"])), 0.30)
        self.assertNotEqual(row["class_mean_shift_ci_low"], "")
        self.assertTrue(float(row["class_mean_shift_ci_low"]) > 0)
        self.assertEqual(row["class_mean_shift_pair"], "2023-2025")
        # the shift holds in two position classes, so the drill is red
        self.assertEqual(int(row["class_mean_shift_classes_at_red_limit"]), 2)
        self.assertEqual(row["verdict"], "RED")
        self.assertTrue(row["holm_class_mean_shift_reject"] in ("True", "true"))
        # the two cohorts do not overlap at all, so the rank separation is one
        self.assertAlmostEqual(abs(float(row["rank_separation_r"])), 1.0, places=6)
        self.assertLess(float(row["rank_separation_p_value"]), 0.01)
        self.assertTrue(row["holm_rank_separation_reject"] in ("True", "true"))

    def test_the_report_names_the_position_classes_of_the_pair(self):
        directory = os.path.join(self.directory, "data")
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(directory)
        os.makedirs(out_dir)
        self._build(directory)
        run_layer_a.main([
            "--data-dir", directory,
            "--out-dir", out_dir,
            "--seed", "31",
            "--n-bootstrap", "100",
        ])
        with open(os.path.join(out_dir, run_layer_a.REPORT_NAME), encoding="utf-8") as handle:
            report = handle.read()
        self.assertIn("MIXED_DRILL", report)
        self.assertIn("DB", report)


# --- D13, the quantities that are never computed --------------------------------


class ForbiddenQuantityTest(LayerATestCase):
    def test_the_source_holds_no_path_to_a_forbidden_quantity(self):
        layer_dir = os.path.join(SCRIPTS_DIR, "layer_a")
        for name in sorted(os.listdir(layer_dir)):
            if not name.endswith(".py"):
                continue
            path = os.path.join(layer_dir, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read().lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(
                    token,
                    text,
                    "%s must not carry a path to %s" % (name, token),
                )

    def test_the_output_carries_no_forbidden_quantity(self):
        directory = os.path.join(self.directory, "data")
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(directory, exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)
        SyntheticData(directory)
        code = run_layer_a.main([
            "--data-dir", directory,
            "--out-dir", out_dir,
            "--seed", "99",
            "--n-bootstrap", "50",
        ])
        self.assertEqual(code, 0)
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        with open(cells_path, encoding="utf-8") as handle:
            header = handle.readline().lower()
        for token in FORBIDDEN_TOKENS:
            self.assertNotIn(token, header)
        report_path = os.path.join(out_dir, run_layer_a.REPORT_NAME)
        with open(report_path, encoding="utf-8") as handle:
            report = handle.read().lower()
        for token in FORBIDDEN_TOKENS:
            self.assertNotIn(token, report)


# --- D14, the cells that carry no statistic -------------------------------------


class MissingValueTest(LayerATestCase):
    def test_a_cell_of_one_athlete_is_reported_and_not_dropped(self):
        directory = os.path.join(self.directory, "data")
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(directory, exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)
        data = SyntheticData(directory)
        # a drill with a single athlete in one year and a second one in another
        rows = [
            tracking_row("2023", "evt", "db202300", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 0), "THIN_DRILL", 1),
            tracking_row("2023", "evt", "db202300", "PLAYER",
                         datetime.datetime(2023, 3, 1, 10, 0, 1), "THIN_DRILL", 1),
        ]
        write_csv(os.path.join(directory, "combine_tracking.csv"), TRACKING_HEADER,
                  data.tracking + rows)
        code = run_layer_a.main([
            "--data-dir", directory,
            "--out-dir", out_dir,
            "--seed", "5",
            "--n-bootstrap", "50",
        ])
        self.assertEqual(code, 0)
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        with open(cells_path, encoding="utf-8") as handle:
            rows_out = list(csv.DictReader(handle))
        thin = [row for row in rows_out if row["drill_name"] == "THIN_DRILL"]
        self.assertEqual(len(thin), 3)
        self.assertEqual(thin[0]["cell_present"], "yes")
        self.assertEqual(thin[0]["n_attempts"], "1")
        self.assertEqual(thin[0]["n_athletes"], "1")
        # the class cannot carry a statistic and says so
        self.assertEqual(thin[0]["class_mean_shift_sd"], "")
        self.assertEqual(thin[0]["rank_separation_r"], "")
        # the drill is red: two of its three years hold no attempt at all
        self.assertEqual(thin[0]["verdict"], "RED")
        report_path = os.path.join(out_dir, run_layer_a.REPORT_NAME)
        with open(report_path, encoding="utf-8") as handle:
            report = handle.read()
        self.assertIn("THIN_DRILL", report)
        self.assertIn("n/a", report)

    def test_a_year_pair_with_one_position_class_is_reported_as_na(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        data = SyntheticData(directory)
        attempts, _ = features.load_attempts(data.tracking_path)
        cells = features.build_cells(attempts)
        classes = features.load_position_classes(data.results_path)
        result = run_layer_a.analyse_drill("DRILL_B", cells, classes, 20, 3)
        for pair in result["pairs"]:
            self.assertIn(pair["status"], ("ok", "n/a"))
            if pair["status"] == "n/a":
                self.assertIn("position classes", pair["reason"])


# --- the run itself ------------------------------------------------------------


class RunTest(LayerATestCase):
    def _run(self, seed="1234"):
        directory = os.path.join(self.directory, "data")
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(directory, exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)
        SyntheticData(directory)
        code = run_layer_a.main([
            "--data-dir", directory,
            "--out-dir", out_dir,
            "--seed", seed,
            "--n-bootstrap", "100",
        ])
        self.assertEqual(code, 0)
        return out_dir

    def test_the_run_writes_the_report_and_the_cells_file(self):
        out_dir = self._run()
        report_path = os.path.join(out_dir, run_layer_a.REPORT_NAME)
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        self.assertTrue(os.path.isfile(report_path))
        self.assertTrue(os.path.isfile(cells_path))
        with open(report_path, encoding="utf-8") as handle:
            report = handle.read()
        for needle in ("cell table", "drill table", "DRILL_A", "PASS_RUSH_DROP",
                       "seed of the resampling", "rank_separation_r"):
            self.assertIn(needle.lower(), report.lower())

    def test_the_cells_file_holds_one_row_per_drill_and_year(self):
        out_dir = self._run()
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        with open(cells_path, encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        drills = sorted({row["drill_name"] for row in rows})
        self.assertEqual(drills, ["DRILL_A", "DRILL_B", "PASS_RUSH_DROP"])
        for drill in drills:
            years = sorted(row["draft_year"] for row in rows if row["drill_name"] == drill)
            self.assertEqual(years, ["2023", "2024", "2025"])

    def test_the_host_named_drill_is_red_in_the_output(self):
        out_dir = self._run()
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        with open(cells_path, encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        verdicts_by_drill = {row["drill_name"]: row["verdict"] for row in rows}
        self.assertEqual(verdicts_by_drill["PASS_RUSH_DROP"], "RED")

    def test_the_coverage_of_the_half_filled_year_is_reported(self):
        out_dir = self._run()
        cells_path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
        with open(cells_path, encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        row_2024 = [row for row in rows
                    if row["drill_name"] == "DRILL_A" and row["draft_year"] == "2024"][0]
        self.assertEqual(row_2024["coverage_numerator"], "6")
        self.assertEqual(row_2024["coverage_denominator"], "12")
        self.assertAlmostEqual(float(row_2024["coverage"]), 0.5, places=6)

    def test_the_same_seed_gives_the_same_numbers(self):
        first_dir = self._run(seed="2024")
        second_dir = self._run(seed="2024")
        with open(os.path.join(first_dir, run_layer_a.CELLS_NAME), encoding="utf-8") as handle:
            first = list(csv.DictReader(handle))
        with open(os.path.join(second_dir, run_layer_a.CELLS_NAME), encoding="utf-8") as handle:
            second = list(csv.DictReader(handle))
        for left, right in zip(first, second):
            self.assertEqual(left["class_mean_shift_sd"], right["class_mean_shift_sd"])
            self.assertEqual(left["class_mean_shift_ci_low"], right["class_mean_shift_ci_low"])
            self.assertEqual(left["variance_ratio_log"], right["variance_ratio_log"])

    def test_the_run_on_the_repository_data_folder_needs_the_freeze_confirmation(self):
        raw_dir = os.path.join(NFL_DIR, "data", "raw")
        if not os.path.isdir(raw_dir):
            self.skipTest("the repository data folder is not present")
        code = run_layer_a.main([
            "--data-dir", raw_dir,
            "--out-dir", os.path.join(self.directory, "out"),
        ])
        self.assertEqual(code, 3)

    def test_the_smoke_mode_writes_nothing(self):
        directory = os.path.join(self.directory, "data")
        os.makedirs(directory)
        SyntheticData(directory)
        out_dir = os.path.join(self.directory, "out")
        os.makedirs(out_dir)
        code = run_layer_a.main(["--data-dir", directory, "--out-dir", out_dir, "--smoke"])
        self.assertEqual(code, 0)
        self.assertEqual(os.listdir(out_dir), [])


if __name__ == "__main__":
    unittest.main()
