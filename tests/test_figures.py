"""Unit tests of the writeup artifacts (the eight figures and tables).

Every test runs on synthetic data written to a temporary folder.  The official
files are never read for a statistic, and the artifacts are never written
outside the temporary folder.

The tests cover what the plan needs from the figures:

* the eight artifacts of section 6 are produced;
* every figure is a parseable SVG that carries the drill names and the sample
  sizes on its face;
* the two markdown tables carry one row per drill, and the drill count is the
  one of the verdict table;
* the verdicts the figures carry are the verdicts of the frozen Layer A
  estimator, so a figure can never disagree with the report;
* the rendering is deterministic: the same input gives the same bytes;
* nothing in the package needs matplotlib (or any other third party module).
"""

import ast
import csv
import datetime
import os
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(TESTS_DIR)
SCRIPTS_DIR = os.path.join(NFL_DIR, "src")
if not os.path.isdir(SCRIPTS_DIR):
    SCRIPTS_DIR = os.path.join(NFL_DIR, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from figures import charts, layer_a_data, layer_b, render, tables  # noqa: E402
from figures.svg import Canvas  # noqa: E402

YEARS = ("2023", "2024", "2025")

#: The drill of the stand-in that Layer A keeps green: every athlete takes it
#: in every year, with the same duration, and the host published a protocol
#: for it.
DRILL_GREEN = "FORTY_YARD_DASH"

#: The drill of the stand-in that Layer A flags yellow: a DB drill whose
#: coverage falls in 2024.
DRILL_FLAGGED = "BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL"

N_DB = 12
N_WR = 8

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

#: The modules the figures package is allowed to import.  Everything else is
#: a third party module, and this machine has none of them.
ALLOWED_IMPORTS = {
    # standard library
    "argparse", "ast", "csv", "datetime", "json", "math", "os", "random", "re",
    "shutil", "sys", "tempfile", "xml", "xml.etree.ElementTree",
    # the project itself
    "nfl_common", "layer_a", "layer_a_prime", "figures",
}

#: The modules the figures package must never import.
FORBIDDEN_IMPORTS = ("matplotlib", "numpy", "pandas", "plotly", "scipy", "seaborn")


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
    """A small Combine file set in the schema of the competition.

    * three draft years, twelve athletes of the class DB and eight of the class WR
    * ``FORTY_YARD_DASH`` is taken by every athlete of every year with the same
      duration, so Layer A keeps it green
    * ``BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL`` is a DB drill whose coverage
      falls in 2024, so Layer A flags it
    """

    def __init__(self, directory):
        self.directory = directory
        self.players = []
        self.results = []
        self.tracking = []
        self._build_players()
        self._build_tracking()
        write_csv(os.path.join(directory, "combine_tracking.csv"),
                  TRACKING_HEADER, self.tracking)
        write_csv(os.path.join(directory, "combine_results.csv"),
                  RESULTS_HEADER, self.results)
        write_csv(os.path.join(directory, "players.csv"), PLAYERS_HEADER, self.players)

    def _build_players(self):
        for year in YEARS:
            for index in range(N_DB):
                nfl_id = "db%s%02d" % (year, index)
                self.players.append([nfl_id, "Defender %s %d" % (year, index), year, "CB",
                                     "2004-01-0%d" % ((index % 9) + 1), "College",
                                     "Conference", 1, index + 1, index + 1])
                self.results.append([year, nfl_id, "DB", "72.0", "200", "4.7"])
            for index in range(N_WR):
                nfl_id = "wr%s%02d" % (year, index)
                self.players.append([nfl_id, "Receiver %s %d" % (year, index), year, "WR",
                                     "2004-02-0%d" % ((index % 9) + 1), "College",
                                     "Conference", 2, index + 1, 40 + index])
                self.results.append([year, nfl_id, "WR", "71.0", "195", "4.5"])

    def _add_attempt(self, year, drill, nfl_id, attempt, event_id, start, n_frames):
        for step in range(n_frames):
            moment = start + datetime.timedelta(seconds=0.1 * step)
            self.tracking.append([
                year, event_id, nfl_id, "PLAYER", iso(moment), "TYPE", drill, attempt,
                "1.0", "2.0", "3.0", "4.0", "5.0", "6.0",
            ])

    def _build_tracking(self):
        for year in YEARS:
            base = datetime.datetime(int(year), 3, 1, 10, 0, 0)
            for index in range(N_DB):
                nfl_id = "db%s%02d" % (year, index)
                if year == "2024" and index >= 6:
                    # the coverage of the flagged drill falls in 2024
                    continue
                for attempt in (1, 2):
                    start = base + datetime.timedelta(seconds=index * 2 + attempt)
                    self._add_attempt(year, DRILL_FLAGGED, nfl_id, attempt,
                                      "evt_%s_%s" % (year, DRILL_FLAGGED), start,
                                      12 + (index * 5) % 17)
            for index in range(N_DB + N_WR):
                nfl_id = "db%s%02d" % (year, index) if index < N_DB else \
                    "wr%s%02d" % (year, index - N_DB)
                for attempt in (1, 2):
                    start = base + datetime.timedelta(seconds=200 + index * 2 + attempt)
                    self._add_attempt(year, DRILL_GREEN, nfl_id, attempt,
                                      "evt_%s_%s" % (year, DRILL_GREEN), start,
                                      40 + (index * 7) % 23)


def svg_text(path):
    """Every text of an SVG file."""
    tree = ElementTree.parse(path)
    root = tree.getroot()
    texts = []
    for element in root.iter():
        if element.tag.endswith("}text") or element.tag == "text":
            texts.append(element.text or "")
        elif element.tag.endswith("}title") or element.tag == "title":
            texts.append(element.text or "")
    return texts


def markdown_rows(path):
    """The data rows of a markdown table (the rows that carry a drill)."""
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        rows.append(cells)
    return rows


class FiguresTestCase(unittest.TestCase):
    """The shared stand-in of the tests."""

    @classmethod
    def setUpClass(cls):
        cls.data_dir = tempfile.mkdtemp(prefix="nfl_figures_test_")
        SyntheticData(cls.data_dir)
        cls.out_dir = tempfile.mkdtemp(prefix="nfl_figures_out_")
        code = render.main([
            "--data-dir", cls.data_dir,
            "--out-dir", cls.out_dir,
            "--n-bootstrap", "100",
        ])
        assert code == 0, "the renderer did not finish"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.data_dir, ignore_errors=True)
        shutil.rmtree(cls.out_dir, ignore_errors=True)


class TestArtifacts(FiguresTestCase):
    """The eight artifacts of the plan, section 6."""

    def test_the_eight_artifacts_are_written(self):
        expected = [
            "artifact_01_verdict_table.md",
            "artifact_02_coverage_heatmap.svg",
            "artifact_03_duration_distributions.svg",
            "artifact_04_class_mean_shift_forest.svg",
            "artifact_05_rank_agreement_matrix.svg",
            "artifact_06_h2_consequence.svg",
            "artifact_07_green_drill_ranking.svg",
            "artifact_08_protocol_checklist.md",
        ]
        self.assertEqual(list(render.ARTIFACTS), expected)
        for name in expected:
            path = os.path.join(self.out_dir, name)
            self.assertTrue(os.path.exists(path), "%s was not written" % name)
            self.assertGreater(os.path.getsize(path), 500, "%s is empty" % name)

    def test_every_figure_is_parseable_xml(self):
        for name in render.ARTIFACTS:
            if not name.endswith(".svg"):
                continue
            path = os.path.join(self.out_dir, name)
            tree = ElementTree.parse(path)
            self.assertEqual(tree.getroot().tag,
                             "{http://www.w3.org/2000/svg}svg")
            self.assertTrue(tree.getroot().get("width"))
            self.assertTrue(tree.getroot().get("height"))

    def test_the_figures_carry_the_drill_names_and_the_sample_sizes(self):
        for name in render.ARTIFACTS:
            if not name.endswith(".svg"):
                continue
            text = "\n".join(svg_text(os.path.join(self.out_dir, name)))
            self.assertIn(DRILL_GREEN, text, "%s does not name the green drill" % name)
            self.assertIn(DRILL_FLAGGED, text, "%s does not name the flagged drill" % name)
        heatmap = "\n".join(svg_text(os.path.join(
            self.out_dir, "artifact_02_coverage_heatmap.svg")))
        self.assertIn("athletes", heatmap)
        self.assertIn("2023", heatmap)
        self.assertIn("2024", heatmap)
        self.assertIn("2025", heatmap)

    def test_the_verdict_is_written_out_and_not_only_a_colour(self):
        text = "\n".join(svg_text(os.path.join(
            self.out_dir, "artifact_02_coverage_heatmap.svg")))
        self.assertIn("GREEN", text)
        self.assertIn("YELLOW", text)
        matrix = "\n".join(svg_text(os.path.join(
            self.out_dir, "artifact_05_rank_agreement_matrix.svg")))
        self.assertIn("verdict", matrix)

    def test_the_two_tables_carry_one_row_per_drill(self):
        context = layer_a_data.collect(self.data_dir, n_boot=100)
        n_drills = len(context["drills"])
        self.assertEqual(n_drills, 2)
        for name in ("artifact_01_verdict_table.md", "artifact_08_protocol_checklist.md"):
            rows = markdown_rows(os.path.join(self.out_dir, name))
            # the header row and the two tables of the file
            data_rows = [row for row in rows if row and row[0] in (
                entry["drill_name"] for entry in context["drills"])]
            self.assertEqual(len(data_rows), n_drills,
                             "%s does not carry one row per drill" % name)
            for row in data_rows:
                self.assertIn(row[1], ("RED", "YELLOW", "GREEN"))

    def test_the_verdicts_of_the_figures_are_the_verdicts_of_layer_a(self):
        """The figures never decide a verdict of their own."""
        context = layer_a_data.collect(self.data_dir, n_boot=100)
        verdicts = {entry["drill_name"]: entry["verdict"] for entry in context["drills"]}
        self.assertEqual(verdicts[DRILL_GREEN], "GREEN")
        self.assertEqual(verdicts[DRILL_FLAGGED], "YELLOW")
        rows = markdown_rows(os.path.join(self.out_dir, "artifact_01_verdict_table.md"))
        for row in rows:
            if row and row[0] in verdicts:
                self.assertEqual(row[1], verdicts[row[0]])

    def test_the_render_is_deterministic(self):
        second = tempfile.mkdtemp(prefix="nfl_figures_out2_")
        try:
            render.main([
                "--data-dir", self.data_dir,
                "--out-dir", second,
                "--n-bootstrap", "100",
            ])
            for name in render.ARTIFACTS:
                first_bytes = open(os.path.join(self.out_dir, name), "rb").read()
                second_bytes = open(os.path.join(second, name), "rb").read()
                self.assertEqual(first_bytes, second_bytes,
                                 "%s is not byte identical between two runs" % name)
        finally:
            shutil.rmtree(second, ignore_errors=True)


class TestPackage(unittest.TestCase):
    """The package itself: standard library only, and no reserved quantity."""

    def _source_files(self):
        package = os.path.join(SCRIPTS_DIR, "figures")
        return [
            os.path.join(package, name)
            for name in sorted(os.listdir(package))
            if name.endswith(".py")
        ]

    def test_the_package_imports_no_third_party_module(self):
        for path in self._source_files():
            tree = ast.parse(open(path, encoding="utf-8").read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                else:
                    continue
                for name in names:
                    root = name.split(".")[0]
                    self.assertIn(root, ALLOWED_IMPORTS,
                                  "%s imports %s" % (os.path.basename(path), name))
                    self.assertNotIn(root, FORBIDDEN_IMPORTS,
                                     "%s imports %s" % (os.path.basename(path), name))

    def test_matplotlib_is_not_needed(self):
        """The figures are written without matplotlib, with or without it."""
        self.assertNotIn("matplotlib", sys.modules)
        for path in self._source_files():
            source = open(path, encoding="utf-8").read()
            self.assertNotIn("import matplotlib", source)
            self.assertNotIn("from matplotlib", source)
        canvas = Canvas(100, 40, title="a title")
        canvas.text(10, 20, "text")
        self.assertIn("<text", canvas.to_svg())

    def test_the_package_never_produces_a_reserved_quantity(self):
        forbidden = ("translation coefficient", "reliability ceiling", "split-half",
                     "split half", "out-of-sample", "out_of_sample", "draft market")
        for path in self._source_files():
            text = open(path, encoding="utf-8").read().lower()
            for token in forbidden:
                self.assertNotIn(token, text,
                                 "%s mentions the reserved quantity %s"
                                 % (os.path.basename(path), token))

    def test_the_detection_floor_helper_is_the_one_of_the_plan(self):
        """The sample size of the checklist comes from the frozen formula."""
        size = layer_b.needed_class_size(1.0)
        self.assertIsNotNone(size)
        self.assertEqual(size, 175)
        # a larger standard deviation needs the same number of athletes
        self.assertEqual(layer_b.needed_class_size(4.0), size)


if __name__ == "__main__":
    unittest.main()
