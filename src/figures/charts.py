"""The six figures of the writeup (artifacts 2 to 7).

Every figure is hand built SVG (no matplotlib on this machine) and every figure
is self contained: it carries its own title, its own units, its own sample
sizes and its own legend.  A colour never carries a verdict on its own — the
verdict is written out in words next to it, and the shape of a marker carries
the year where a colour cannot.

Only the standard library is used.
"""

import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from layer_a import stats, verdicts  # noqa: E402

from figures import palette  # noqa: E402
from figures.svg import Canvas  # noqa: E402

#: The shape that carries the draft year in the figures that use a colour for
#: something else.
YEAR_MARKERS = ("circle", "square", "triangle")

#: The bottom of the header block: the title, up to three lines of subtitle
#: and the rule under them.
HEADER_RULE_Y = 82

#: The width of the text of a line, as a share of its font size.  It is the
#: average width of Helvetica, close enough to keep a line inside the canvas.
CHARACTER_WIDTH = 0.52


# --- shared helpers ---------------------------------------------------------------


def _text_width(text, size):
    """The width of a text at a given font size."""
    return len(str(text)) * size * CHARACTER_WIDTH


def _wrap(text, size, width):
    """A text broken into the lines that fit into a width."""
    lines = []
    current = ""
    for word in str(text).split():
        candidate = word if not current else current + " " + word
        if _text_width(candidate, size) <= width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _header(canvas, title, subtitle_lines):
    """The title, the subtitle and the rule of a figure."""
    canvas.text(16, 26, title, size=15, weight="bold", fill=palette.TEXT)
    for index, line in enumerate(subtitle_lines):
        canvas.text(16, 45 + 13 * index, line, size=10.5, fill=palette.TEXT_SOFT)
    canvas.line(16, HEADER_RULE_Y, canvas.width - 16, HEADER_RULE_Y,
                stroke=palette.RULE, stroke_width=1)


def _footer(canvas, lines, y):
    """The notes under a figure."""
    for index, line in enumerate(lines):
        canvas.text(16, y + index * 12, line, size=8.5, fill=palette.TEXT_SOFT)
    return y + len(lines) * 12


def _clip(text, width):
    """A text that fits into a column."""
    text = str(text)
    if len(text) <= width:
        return text
    return text[:max(1, width - 1)] + "…"


def _number(value, digits=2):
    """A number of a figure, or n/a."""
    if value is None:
        return "n/a"
    return ("%%.%df" % digits) % value


def _signed(value, digits=2):
    """A signed number of a figure, or n/a."""
    if value is None:
        return "n/a"
    return ("%%+.%df" % digits) % value


def _marker(canvas, shape, x, y, size, fill, stroke):
    """A marker of the given shape, centred on (x, y)."""
    if shape == "square":
        canvas.rect(x - size, y - size, size * 2, size * 2, fill=fill, stroke=stroke,
                    stroke_width=1)
    elif shape == "triangle":
        canvas.polygon(
            [(x, y - size * 1.2), (x - size * 1.1, y + size * 0.9),
             (x + size * 1.1, y + size * 0.9)],
            fill=fill, stroke=stroke, stroke_width=1,
        )
    else:
        canvas.circle(x, y, size, fill=fill, stroke=stroke, stroke_width=1)


def _verdict_chip(canvas, x, y, verdict, size=8.5):
    """The verdict of a drill, written out and coloured."""
    color = palette.VERDICT_COLORS.get(verdict, palette.TEXT_SOFT)
    canvas.text(x, y, verdict or "n/a", size=size, fill=color, weight="bold")


def _cells_by_drill(context):
    """The cells of the canonical file, grouped by drill."""
    grouped = {}
    for cell in context["cells"]:
        grouped.setdefault(cell.get("drill_name"), {})[cell.get("draft_year")] = cell
    return grouped


def _drill_cells(context, drill):
    """The cells of one drill, by year."""
    return _cells_by_drill(context).get(drill, {})


def _worst_shift(context, drill):
    """The class mean shift that carries the row of a drill in the forest plot."""
    best = None
    for pair in (context.get("pairs") or {}).get(drill, {}).values():
        for record in (pair.get("classes") or {}).values():
            estimate = (record.get("shift") or {}).get("estimate")
            if estimate is None:
                continue
            if best is None or abs(estimate) > abs(best["shift"]["estimate"]):
                best = {
                    "class": record["class"],
                    "pair": pair["pair"],
                    "n_y1": record.get("n_y1"),
                    "n_y2": record.get("n_y2"),
                    "eligible": record.get("eligible"),
                    "shift": record["shift"],
                }
    return best


def _pair_rank(context, drill, pair_label):
    """The rank separation of a drill in one year pair, worst class first."""
    pair = (context.get("pairs") or {}).get(drill, {}).get(pair_label)
    if not pair:
        return None
    best = None
    for record in (pair.get("classes") or {}).values():
        estimate = (record.get("rank") or {}).get("estimate")
        if estimate is None:
            continue
        if best is None or abs(estimate) > abs(best["rank"]["estimate"]):
            best = {
                "class": record["class"],
                "n_y1": record.get("n_y1"),
                "n_y2": record.get("n_y2"),
                "rank": record["rank"],
            }
    return best


def _drill_verdict(context, drill):
    """The verdict of a drill."""
    for entry in context["drills"]:
        if entry.get("drill_name") == drill:
            return entry.get("verdict")
    return None


def _shift_of(context, drill):
    """The worst class mean shift of a drill, from the canonical file."""
    for entry in context["drills"]:
        if entry.get("drill_name") == drill:
            return entry.get("class_mean_shift_sd")
    return None


# --- artifact 2: the coverage heatmap ---------------------------------------------


def coverage_heatmap(context):
    """Artifact 2: the coverage of every drill and draft year."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    grouped = _cells_by_drill(context)
    thresholds = context.get("thresholds") or verdicts.THRESHOLDS

    left = 16
    label_width = 320
    column_width = 190
    verdict_width = 76
    width = left * 2 + label_width + 3 * column_width + verdict_width
    top = 112
    row_height = 21
    legend_height = 132

    title = "Where the released attempts thin out — coverage by drill and draft year"
    subtitle = (
        "Coverage = the athletes of the year who did the drill, over the athletes of the "
        "same year whose position class is one the drill draws on. %d drills, %d athletes, "
        "%d attempts." % (
            len(drills), context.get("n_athletes", 0),
            context.get("counters", {}).get("attempts", 0),
        )
    )
    footer = [
        "* A drill that did not happen in a year has a coverage of 0 over the eligible "
        "athletes of that year; a year without an eligible athlete has no coverage at all.",
        "* The host states that attempts with poor or unusable tracking data are not in the "
        "release, so a coverage gap has two readings: a change of the measurement protocol, "
        "or more attempts dropped for tracking quality. The released files cannot separate them.",
        "* The number of the cell is the number of athletes of the year who did the drill over "
        "the number of athletes of the year the drill draws on.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))
    height = top + len(drills) * row_height + legend_height + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="Coverage of every drill and draft year",
        description=(
            "A heat map of the share of the eligible athletes of a draft year who did the "
            "drill, one row per drill and one column per draft year."
        ),
    )
    _header(canvas, title, subtitle_lines)

    first_x = left + label_width
    for index, year in enumerate(context["years"]):
        x = first_x + index * column_width
        canvas.text(x + column_width / 2.0, 102, year, size=11, weight="bold",
                    anchor="middle", fill=palette.TEXT)
    canvas.text(first_x + 3 * column_width + verdict_width / 2.0, 102, "verdict",
                size=11, weight="bold", anchor="middle", fill=palette.TEXT)

    for index, drill in enumerate(drills):
        y = top + index * row_height
        canvas.text(left + label_width - 8, y + 14, _clip(drill, 44), size=8.5,
                    anchor="end", fill=palette.TEXT)
        cells = grouped.get(drill, {})
        coverage_values = {
            year: cells[year].get("coverage") if year in cells else None
            for year in context["years"]
        }
        medians = {}
        for year in context["years"]:
            others = [
                value for other, value in coverage_values.items()
                if other != year and value is not None
            ]
            medians[year] = stats.percentile(others, 0.5) if len(others) >= 2 else None
        for column, year in enumerate(context["years"]):
            x = first_x + column * column_width
            cell = cells.get(year) or {}
            value = cell.get("coverage")
            level = None
            if value is not None and medians[year] is not None:
                if value < thresholds["coverage_red_ratio"] * medians[year]:
                    level = verdicts.RED
                elif value < thresholds["coverage_yellow_ratio"] * medians[year]:
                    level = verdicts.YELLOW
            background = palette.coverage_color(value if value is not None else 0.0)
            canvas.rect(x + 2, y + 1, column_width - 4, row_height - 3, fill=background,
                        stroke=palette.VERDICT_COLORS.get(level, "none") if level else "none",
                        stroke_width=2.0 if level else 1.0)
            text_color = palette.readable_on(background)
            head = "%d%%" % int(round(100 * value)) if value is not None else "n/a"
            if level:
                head = "%s  %s" % (head, level)
            canvas.text(x + column_width / 2.0, y + 10, head, size=9,
                        anchor="middle", fill=text_color,
                        weight="bold" if level else "normal")
            athletes = cell.get("n_athletes")
            eligible = cell.get("coverage_denominator")
            detail = "n/a"
            if athletes is not None and eligible:
                detail = "%d of %d athletes" % (athletes, eligible)
            canvas.text(x + column_width / 2.0, y + 18, detail, size=7,
                        anchor="middle", fill=text_color)
        _verdict_chip(canvas, first_x + 3 * column_width + 10, y + 14,
                      _drill_verdict(context, drill))
        if index < len(drills) - 1:
            canvas.line(left, y + row_height, width - left, y + row_height,
                        stroke=palette.GRID, stroke_width=0.5)

    # the legend of the ramp
    legend_y = top + len(drills) * row_height + 22
    canvas.text(left, legend_y, "coverage", size=9, weight="bold", fill=palette.TEXT)
    ramp_x = left + 70
    ramp_width = 240
    steps = 24
    for index in range(steps):
        value = index / float(steps - 1)
        canvas.rect(ramp_x + ramp_width * value / steps, legend_y - 9,
                    ramp_width / steps + 1, 10,
                    fill=palette.coverage_color(value))
    canvas.rect(ramp_x, legend_y - 9, ramp_width, 10, fill="none", stroke=palette.AXIS,
                stroke_width=0.5)
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = ramp_x + ramp_width * tick
        canvas.line(x, legend_y + 2, x, legend_y + 6, stroke=palette.AXIS, stroke_width=1)
        canvas.text(x, legend_y + 16, "%d%%" % int(round(100 * tick)), size=7.5,
                    anchor="middle", fill=palette.TEXT_SOFT)
    canvas.text(ramp_x + ramp_width + 24, legend_y, "the shade is the coverage", size=8.5,
                fill=palette.TEXT_SOFT)
    canvas.text(ramp_x + ramp_width + 24, legend_y + 13,
                "RED / YELLOW in a cell = the coverage rule of the plan fired for that year",
                size=8.5, fill=palette.TEXT_SOFT)

    _footer(canvas, footer_lines, legend_y + 36)
    return canvas.to_svg()


# --- artifact 3: the attempt duration distributions --------------------------------


def duration_distributions(context):
    """Artifact 3: the attempt duration distribution of every drill and year."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    grouped = _cells_by_drill(context)
    years = list(context["years"])

    # the truncation ratio of every cell: the p95 of the year over the median
    # of the p95 of the other two years (the rule of the plan, D11).
    ratios = {}
    for drill in drills:
        cells = grouped.get(drill, {})
        p95 = {year: (cells.get(year) or {}).get("duration_p95_s") for year in years}
        for year in years:
            others = [value for other, value in p95.items()
                      if other != year and value is not None]
            if p95.get(year) is None or len(others) < 2:
                ratios[(drill, year)] = None
                continue
            median = stats.percentile(others, 0.5)
            ratios[(drill, year)] = (p95[year] / median) if median else None

    flagged = [(drill, year) for (drill, year), value in ratios.items()
               if value is not None and value < verdicts.THRESHOLDS["censoring_p95_ratio"]]
    if flagged:
        worst_drill, worst_year = min(flagged, key=lambda item: ratios[item])
    else:
        worst_drill, worst_year = drills[0], years[0]

    left = 16
    width = 980
    plot_top = 124
    plot_height = 190
    plot_bottom = plot_top + plot_height
    panel_b_title = plot_bottom + 54
    panel_b_top = panel_b_title + 22
    row_height = 15
    legend_y = panel_b_top + len(drills) * row_height + 26

    title = "Is a year's duration cut at the top? — attempt durations by drill and year"
    subtitle = (
        "Attempt durations in seconds (the span of the tracking frames of the attempt, "
        "player only). Upper panel: the drill with the strongest truncation evidence. "
        "Lower panel: the p95 of every drill and year over the median of the p95 of the "
        "other two years; the rule fires below 0.75."
    )
    footer = [
        "* The rows of the lower panel are sorted by the smallest ratio of the drill, so the "
        "drills with the strongest evidence are at the top; the upper panel shows that drill.",
        "* The rule of the plan (D11) fires when the p95 of a year is below 0.75 times the median "
        "of the p95 of the other two years, or when the change-point scan finds a hard ceiling.",
        "* A duration is the span of the frames of the attempt at 10 Hz, not the clock time of the "
        "drill and not the published duration of the drill.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))
    height = legend_y + 24 + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="Attempt duration distribution by drill and draft year",
        description=(
            "The empirical distribution of the attempt durations of the drill with the "
            "strongest truncation evidence, and the truncation ratio of every drill "
            "and year."
        ),
    )
    _header(canvas, title, subtitle_lines)

    # --- panel A: the empirical distribution of the drill with the best evidence
    durations = (context.get("durations") or {}).get(worst_drill, {})
    plot_left = left + 58
    plot_right = width - 170
    longest = 0.0
    for year in years:
        for value in durations.get(year, []) or []:
            longest = max(longest, value)
    x_max = (longest * 1.05) if longest > 0 else 1.0

    canvas.text(left, plot_top - 12,
                "%s — empirical distribution of the attempt durations" % worst_drill,
                size=10, weight="bold", fill=palette.TEXT)
    legend_x = width - 16 - 3 * 150
    for index, year in enumerate(years):
        cell = _drill_cells(context, worst_drill).get(year) or {}
        _marker(canvas, YEAR_MARKERS[index], legend_x, plot_top - 15, 3.4,
                palette.YEAR_COLORS.get(year, palette.TEXT),
                palette.YEAR_COLORS.get(year, palette.TEXT))
        canvas.text(legend_x + 9, plot_top - 12,
                    "%s: n = %d attempts" % (year, cell.get("n_attempts") or 0),
                    size=8, fill=palette.YEAR_COLORS.get(year, palette.TEXT))
        legend_x += 150
    canvas.line(plot_left, plot_bottom, plot_right, plot_bottom, stroke=palette.AXIS,
                stroke_width=1)
    canvas.line(plot_left, plot_top, plot_left, plot_bottom, stroke=palette.AXIS,
                stroke_width=1)
    for step in range(0, 5):
        value = step / 4.0
        y = plot_bottom - value * (plot_bottom - plot_top)
        canvas.line(plot_left, y, plot_right, y, stroke=palette.GRID, stroke_width=0.5)
        canvas.text(plot_left - 6, y + 3, "%d%%" % int(round(100 * value)), size=7.5,
                    anchor="end", fill=palette.TEXT_SOFT)
    for step in range(0, 6):
        value = x_max * step / 5.0
        x = plot_left + (plot_right - plot_left) * step / 5.0
        canvas.text(x, plot_bottom + 13, "%s s" % _number(value, 1), size=7.5,
                    anchor="middle", fill=palette.TEXT_SOFT)
    canvas.text((plot_left + plot_right) / 2.0, plot_bottom + 28,
                "attempt duration (seconds)", size=8.5, anchor="middle",
                fill=palette.TEXT_SOFT)

    for index, year in enumerate(years):
        values = sorted(durations.get(year, []) or [])
        if not values:
            continue
        color = palette.YEAR_COLORS.get(year, palette.TEXT)
        total = float(len(values))
        points = [(plot_left, plot_bottom)]
        for position, value in enumerate(values):
            x = plot_left + (plot_right - plot_left) * (value / x_max)
            points.append((x, plot_bottom - position / total * (plot_bottom - plot_top)))
            points.append((x, plot_bottom - (position + 1) / total * (plot_bottom - plot_top)))
        canvas.polyline(points, stroke=color, stroke_width=1.6)
        cell = _drill_cells(context, worst_drill).get(year) or {}
        p95 = cell.get("duration_p95_s")
        if p95 is not None:
            x = plot_left + (plot_right - plot_left) * (p95 / x_max)
            canvas.line(x, plot_top, x, plot_bottom, stroke=color, stroke_width=1,
                        dash="3,3")
            anchor = "end" if x > plot_left + (plot_right - plot_left) * 0.75 else "start"
            offset = -3 if anchor == "end" else 3
            canvas.text(x + offset, plot_top + 10 + 11 * index,
                        "%s p95 %s s" % (year, _number(p95, 2)), size=7.5, fill=color,
                        anchor=anchor)
    others = []
    for other in years:
        if other == worst_year:
            continue
        value = (_drill_cells(context, worst_drill).get(other) or {}).get("duration_p95_s")
        if value is not None:
            others.append(value)
    if len(others) >= 2:
        limit = 0.75 * stats.percentile(others, 0.5)
        x = plot_left + (plot_right - plot_left) * (limit / x_max)
        canvas.line(x, plot_top, x, plot_bottom, stroke=palette.RULE, stroke_width=1.4,
                    dash="5,3")
        canvas.text(x + 3, plot_bottom - 8,
                    "the 0.75 limit of the rule (%s s)" % _number(limit, 2),
                    size=7.5, fill=palette.RULE)

    # --- panel B: the truncation ratio of every drill
    canvas.text(left, panel_b_title,
                "Truncation ratio of every drill and year: the p95 of the year over the "
                "median of the p95 of the other two years",
                size=10, weight="bold", fill=palette.TEXT)
    axis_left = left + 250
    axis_right = width - 130
    axis_top = panel_b_top
    axis_bottom = axis_top + len(drills) * row_height
    ratio_max = 1.2
    for value in ratios.values():
        if value is not None:
            ratio_max = max(ratio_max, value * 1.05)
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
        if tick > ratio_max:
            continue
        x = axis_left + (axis_right - axis_left) * tick / ratio_max
        color = palette.RULE if tick == 0.75 else palette.GRID
        width_line = 1.4 if tick == 0.75 else 1
        dash = "5,3" if tick == 0.75 else None
        canvas.line(x, axis_top, x, axis_bottom, stroke=color, stroke_width=width_line,
                    dash=dash)
        canvas.text(x, axis_bottom + 13, "%s" % _number(tick, 2), size=7.5, anchor="middle",
                    fill=palette.TEXT_SOFT)
    canvas.text(axis_left + 4, axis_top - 8, "the dashed line is the rule of the plan (0.75)",
                size=8, fill=palette.RULE)
    ordered = sorted(
        drills,
        key=lambda drill: min(
            [value for (other, year), value in ratios.items() if other == drill
             and value is not None] or [99.0]),
    )
    for index, drill in enumerate(ordered):
        y = axis_top + index * row_height + row_height / 2.0
        canvas.text(axis_left - 8, y + 3, _clip(drill, 40), size=8, anchor="end",
                    fill=palette.TEXT)
        for column, year in enumerate(years):
            value = ratios.get((drill, year))
            if value is None:
                continue
            x = axis_left + (axis_right - axis_left) * min(value, ratio_max) / ratio_max
            _marker(canvas, YEAR_MARKERS[column], x, y, 3.2,
                    palette.YEAR_COLORS.get(year, palette.TEXT),
                    palette.YEAR_COLORS.get(year, palette.TEXT))
            if value < verdicts.THRESHOLDS["censoring_p95_ratio"]:
                canvas.text(x + 6, y + 3, "R", size=7.5, fill=palette.VERDICT_COLORS["RED"],
                            weight="bold")
        smallest = min(
            [value for (other, year), value in ratios.items() if other == drill
             and value is not None] or [None])
        if smallest is not None:
            canvas.text(axis_right + 10, y + 3, _number(smallest, 2), size=7.5,
                        fill=palette.TEXT_SOFT)
    canvas.text(axis_right + 10, axis_bottom + 13, "smallest ratio", size=7.5,
                fill=palette.TEXT_SOFT)

    for index, year in enumerate(years):
        x = left + index * 120
        _marker(canvas, YEAR_MARKERS[index], x, legend_y - 3, 3.4,
                palette.YEAR_COLORS.get(year, palette.TEXT),
                palette.YEAR_COLORS.get(year, palette.TEXT))
        canvas.text(x + 9, legend_y, year, size=8.5, fill=palette.TEXT)
    canvas.text(left + 3 * 120, legend_y, "R = the truncation rule fired (red)", size=8.5,
                fill=palette.VERDICT_COLORS["RED"])

    _footer(canvas, footer_lines, legend_y + 22)
    return canvas.to_svg()


# --- artifact 4: the class mean shift forest plot ----------------------------------


def class_mean_shift_forest(context):
    """Artifact 4: the class mean shift of every drill, in pooled SD units."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    rows = []
    for drill in drills:
        worst = _worst_shift(context, drill)
        if worst is None:
            continue
        rows.append((drill, worst))
    rows.sort(key=lambda item: -abs(item[1]["shift"]["estimate"]))

    left = 16
    width = 1000
    top = 118
    row_height = 16
    label_right = 300
    class_right = 424
    plot_left = 448
    plot_right = 800
    text_left = 816

    title = "Which drills moved, and by how much — class mean shift in pooled SD units"
    subtitle = (
        "The largest class mean shift of every drill over the position classes and the "
        "three year pairs, with the 95%% percentile bootstrap interval of the frozen "
        "estimator (%d resamples, seed %d). A filled marker is an interval that excludes "
        "zero; an interval that runs past the edge of the axis is cut and marked with an "
        "arrow." % (context.get("n_bootstrap", 0), context.get("seed", 0))
    )
    footer = [
        "* The shift is the difference of the means of the two years inside one position class, "
        "in pooled standard deviations of the athlete level metric (the median of the attempt "
        "durations of the athlete in the cell).",
        "* The three draft cohorts do not overlap, so no athlete is measured twice; the interval "
        "is the percentile interval of a bootstrap that resamples the athletes inside their class.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))

    largest = 0.0
    for _drill, worst in rows:
        estimate = worst["shift"]["estimate"]
        if estimate is not None:
            largest = max(largest, abs(estimate))
    # The axis is fixed, so that the bars of the rules stay readable and the
    # figure can be compared with another run.  A shift that runs past the edge
    # is cut and marked with an arrow.
    limit = 0.75 if largest > 0.45 else 0.45
    axis_bottom = top + len(rows) * row_height + 6
    legend_y = axis_bottom + 52
    height = legend_y + 58 + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="Class mean shift by drill, in pooled standard deviations",
        description=(
            "A forest plot of the largest class mean shift of every drill over the "
            "position classes and the year pairs, with its 95% bootstrap interval."
        ),
    )
    _header(canvas, title, subtitle_lines)

    def to_x(value):
        return plot_left + (plot_right - plot_left) * (value + limit) / (2 * limit)

    axis_top = top - 16
    if not rows:
        canvas.text(plot_left + 60, top + 40,
                    "No drill of this run carries a class mean shift: the within class "
                    "variance of the athlete level metric is zero, so the shift is not "
                    "defined.", size=9.5, fill=palette.TEXT_SOFT)
    for tick in (-limit, -0.30, -0.15, 0.0, 0.15, 0.30, limit):
        if abs(tick) > limit:
            continue
        x = to_x(tick)
        if tick == 0.0:
            canvas.line(x, axis_top, x, axis_bottom, stroke=palette.RULE, stroke_width=1.2)
        else:
            canvas.line(x, axis_top, x, axis_bottom, stroke=palette.GRID, stroke_width=1,
                        dash="4,3")
        canvas.text(x, axis_bottom + 14, "%+.2f" % tick, size=8, anchor="middle",
                    fill=palette.TEXT_SOFT)
    canvas.text((plot_left + plot_right) / 2.0, axis_bottom + 28,
                "class mean shift (pooled standard deviations of the athlete level metric)",
                size=8.5, anchor="middle", fill=palette.TEXT_SOFT)
    canvas.text(plot_left - 8, axis_top - 4, "shift", size=8, anchor="end",
                fill=palette.TEXT_SOFT)

    thresholds = context.get("thresholds") or verdicts.THRESHOLDS
    for index, (drill, worst) in enumerate(rows):
        y = top + index * row_height + row_height / 2.0
        estimate = worst["shift"]["estimate"]
        low = worst["shift"].get("ci_low")
        high = worst["shift"].get("ci_high")
        canvas.text(label_right, y + 3, _clip(drill, 40), size=8, anchor="end",
                    fill=palette.TEXT)
        canvas.text(class_right, y + 3,
                    "%s %s" % (worst["class"], worst["pair"]), size=7.5, anchor="end",
                    fill=palette.TEXT_SOFT)
        if low is not None and high is not None:
            left_edge = max(plot_left, to_x(low))
            right_edge = min(plot_right, to_x(high))
            canvas.line(left_edge, y, right_edge, y, stroke=palette.TEXT_SOFT,
                        stroke_width=1.2)
            if low < -limit:
                canvas.polygon(
                    [(plot_left - 5, y - 4), (plot_left - 5, y + 4), (plot_left, y)],
                    fill=palette.TEXT_SOFT, stroke="none",
                )
            else:
                canvas.line(left_edge, y - 3, left_edge, y + 3, stroke=palette.TEXT_SOFT,
                            stroke_width=1.2)
            if high > limit:
                canvas.polygon(
                    [(plot_right + 5, y - 4), (plot_right + 5, y + 4), (plot_right, y)],
                    fill=palette.TEXT_SOFT, stroke="none",
                )
            else:
                canvas.line(right_edge, y - 3, right_edge, y + 3, stroke=palette.TEXT_SOFT,
                            stroke_width=1.2)
        excludes_zero = bool(low is not None and high is not None
                             and (low > 0 or high < 0))
        if abs(estimate) >= thresholds["shift_red"]:
            color = palette.VERDICT_COLORS[verdicts.RED]
        elif abs(estimate) >= thresholds["shift_yellow"]:
            color = palette.VERDICT_COLORS[verdicts.YELLOW]
        else:
            color = palette.TEXT_SOFT
        marker_x = to_x(estimate)
        clipped = False
        if marker_x < plot_left:
            marker_x = plot_left
            clipped = True
        elif marker_x > plot_right:
            marker_x = plot_right
            clipped = True
        _marker(canvas, "circle", marker_x, y, 3.6,
                color if excludes_zero else "#ffffff", color)
        if clipped:
            direction = -1 if estimate < 0 else 1
            canvas.polygon(
                [(marker_x + direction * 8, y - 4), (marker_x + direction * 8, y + 4),
                 (marker_x, y)],
                fill=color, stroke="none",
            )
        interval = "[%s, %s]" % (_number(low, 2), _number(high, 2))
        canvas.text(text_left, y + 3, "%s  %s" % (_signed(estimate, 2), interval),
                    size=8, fill=palette.TEXT)
        canvas.text(text_left + 104, y + 3,
                    "n=%s/%s" % (worst.get("n_y1"), worst.get("n_y2")), size=7.5,
                    fill=palette.TEXT_SOFT)
        _verdict_chip(canvas, text_left + 146, y + 3, _drill_verdict(context, drill),
                      size=7.5)

    canvas.text(left, legend_y, "the rules of the plan (section 5.2)", size=9,
                weight="bold", fill=palette.TEXT)
    canvas.text(left, legend_y + 13,
                "a filled marker is a 95%% interval that excludes zero; the lines are the "
                "bars of the rules: yellow at %.2f SD, red at %.2f SD"
                % (thresholds["shift_yellow"], thresholds["shift_red"]),
                size=8.5, fill=palette.TEXT_SOFT)
    canvas.text(left, legend_y + 26,
                "a class with fewer than %d athletes in one of the two years is reported here "
                "but kept out of the rules of the plan" % thresholds["min_class_size"],
                size=8.5, fill=palette.TEXT_SOFT)
    canvas.text(left, legend_y + 39,
                "the value of a row is the largest shift of the drill over its position "
                "classes and its year pairs; the class and the pair that carry it are named",
                size=8.5, fill=palette.TEXT_SOFT)

    _footer(canvas, footer_lines, legend_y + 58)
    return canvas.to_svg()


# --- artifact 5: the cross year rank agreement matrix --------------------------------


def rank_agreement_matrix(context):
    """Artifact 5: the rank separation of every drill and year pair."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    years = list(context["years"])
    pairs = ["%s-%s" % (years[0], years[1]), "%s-%s" % (years[0], years[2]),
             "%s-%s" % (years[1], years[2])]

    left = 16
    label_width = 340
    column_width = 150
    verdict_width = 90
    width = left * 2 + label_width + 3 * column_width + verdict_width
    top = 118
    row_height = 20

    title = "Where two drafts rank the athletes alike — rank separation by drill and year pair"
    subtitle = (
        "The rank-biserial correlation of the athlete level metric between the two cohorts "
        "of a year pair, inside one position class; 0 means the two cohorts are exchangeable "
        "in rank. The value of a cell is the largest absolute value over the position classes."
    )
    footer = [
        "* The three draft cohorts are disjoint, so no athlete is measured in two drafts and a "
        "paired rank correlation does not exist; the statistic is the rank-biserial correlation "
        "of the pooled ranks (plan section 4.3).",
        "* The rule of the plan fires at |r| = %.2f with the Holm-Bonferroni correction over the "
        "family of drill by metric tests." % verdicts.THRESHOLDS["rank_separation_yellow"],
        "* A cell without a value is a year pair without a position class that carries a statistic.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))
    legend_y = top + len(drills) * row_height + 24
    height = legend_y + 52 + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="Cross year rank agreement by drill",
        description=(
            "A matrix of the rank-biserial correlation between the draft years of every "
            "drill, one row per drill and one column per year pair."
        ),
    )
    _header(canvas, title, subtitle_lines)

    first_x = left + label_width
    for index, pair in enumerate(pairs):
        x = first_x + index * column_width
        canvas.text(x + column_width / 2.0, 104, pair, size=11, weight="bold",
                    anchor="middle", fill=palette.TEXT)
    canvas.text(first_x + 3 * column_width + verdict_width / 2.0, 104, "verdict",
                size=11, weight="bold", anchor="middle", fill=palette.TEXT)

    for index, drill in enumerate(drills):
        y = top + index * row_height
        holm = (context.get("holm") or {}).get("rank|%s" % drill) or {}
        marker = " ★" if holm.get("reject") else ""
        canvas.text(left + label_width - 8, y + 13, _clip(drill, 44) + marker, size=8.5,
                    anchor="end", fill=palette.TEXT)
        for column, pair in enumerate(pairs):
            x = first_x + column * column_width
            record = _pair_rank(context, drill, pair)
            value = record["rank"]["estimate"] if record else None
            background = palette.rank_color(value)
            canvas.rect(x + 2, y + 1, column_width - 4, row_height - 3, fill=background,
                        stroke="#ffffff", stroke_width=0.5)
            canvas.text(x + column_width / 2.0, y + 13, _signed(value, 3), size=9,
                        anchor="middle", fill=palette.readable_on(background))
        _verdict_chip(canvas, first_x + 3 * column_width + 12, y + 13,
                      _drill_verdict(context, drill))
        if index < len(drills) - 1:
            canvas.line(left, y + row_height, width - left, y + row_height,
                        stroke=palette.GRID, stroke_width=0.5)

    canvas.text(left, legend_y, "rank separation r", size=9, weight="bold", fill=palette.TEXT)
    ramp_x = left + 110
    ramp_width = 260
    steps = 26
    for index in range(steps):
        value = -1.0 + 2.0 * index / float(steps - 1)
        canvas.rect(ramp_x + ramp_width * index / steps, legend_y - 9,
                    ramp_width / steps + 1, 10, fill=palette.rank_color(value))
    for tick in (-1.0, -0.5, 0.0, 0.5, 1.0):
        x = ramp_x + ramp_width * (tick + 1.0) / 2.0
        canvas.text(x, legend_y + 15, "%+.1f" % tick, size=7.5, anchor="middle",
                    fill=palette.TEXT_SOFT)
    canvas.text(ramp_x + ramp_width + 24, legend_y,
                "blue: the second cohort ranks below the first; red: above", size=8.5,
                fill=palette.TEXT_SOFT)
    canvas.text(ramp_x + ramp_width + 24, legend_y + 13,
                "★ = the rank test of the drill survives the Holm-Bonferroni correction",
                size=8.5, fill=palette.TEXT_SOFT)

    _footer(canvas, footer_lines, legend_y + 36)
    return canvas.to_svg()


# --- artifact 6: the H2 consequence test ----------------------------------------------


def h2_consequence(context):
    """Artifact 6: the cross year separation of the flagged drills against the green ones."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    shifts = []
    without_shift = 0
    for drill in drills:
        value = _shift_of(context, drill)
        if value is None:
            without_shift += 1
            continue
        shifts.append((drill, abs(value), _drill_verdict(context, drill)))
    flagged = [item for item in shifts if item[2] in (verdicts.RED, verdicts.YELLOW)]
    green = [item for item in shifts if item[2] == verdicts.GREEN]

    left = 16
    width = 980
    top = 118
    band_height = 96
    gap = 26
    panel_b_top = top + 2 * band_height + gap + 74
    histogram_height = 150
    legend_y = panel_b_top + histogram_height + 46

    title = "Do the flags matter? — the cross year separation of the flagged drills"
    subtitle = (
        "The largest class mean shift of every drill (absolute value, pooled SD units), "
        "grouped by the verdict of the plan. %d drills: %d flagged (red or yellow), "
        "%d green. %d drill(s) carry no class mean shift at all, because the within class "
        "variance of the athlete metric is zero."
        % (len(shifts), len(flagged), len(green), without_shift)
    )
    footer = [
        "* The rule of the plan (section 5.4) asks for a cross year model with an interaction "
        "between the year and the flag of the drill, and calls a drill suppressed when the "
        "interaction reaches 0.10 SD with an interval that excludes zero. That model is not "
        "computed in this build; the figure above is the descriptive counterpart, computed from "
        "the statistics of Layer A, and it carries no p value and no coefficient.",
        "* The green set of this run holds %d drills. An empty green set is a reported result "
        "(plan section 2.4), not a reason to leave the comparison out of the writeup."
        % len(green),
        "* Every marker is a drill, and the colour of a marker is the verdict of the plan, "
        "which is also written out in the tables of artifacts 1 and 8.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))
    height = legend_y + 24 + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="H2 consequence test: the flagged drills against the green ones",
        description=(
            "The cross year class mean shift of the flagged drills and of the green "
            "drills, and the distribution of that shift over the verdict groups."
        ),
    )
    _header(canvas, title, subtitle_lines)

    maximum = 0.35
    for _drill, value, _verdict in shifts:
        maximum = max(maximum, value * 1.1)
    plot_left = left + 190
    plot_right = width - 110

    def to_x(value):
        return plot_left + (plot_right - plot_left) * min(value, maximum) / maximum

    bands = [("flagged (red or yellow)", flagged), ("green", green)]
    for index, (name, members) in enumerate(bands):
        y = top + index * (band_height + gap)
        canvas.text(left, y + 12, name, size=10, weight="bold", fill=palette.TEXT)
        canvas.text(left, y + 25, "%d drills" % len(members), size=8.5,
                    fill=palette.TEXT_SOFT)
        if not members:
            if name == "green":
                canvas.text(plot_left, y + 34,
                            "the green set is empty: no drill of this run is comparable across "
                            "the three drafts", size=9.5, fill=palette.VERDICT_COLORS["RED"])
            elif without_shift:
                canvas.text(plot_left, y + 34,
                            "no drill of this group carries a class mean shift: the within "
                            "class variance of the athlete metric is zero, so the shift is not "
                            "defined", size=9.5, fill=palette.TEXT_SOFT)
            else:
                canvas.text(plot_left, y + 34, "no drill in this group", size=9.5,
                            fill=palette.TEXT_SOFT)
            canvas.text(plot_left, y + 48,
                        "the comparison the plan asks for cannot be made on this run; the "
                        "ranking of the green drills (artifact 7) is empty for the same reason",
                        size=8.5, fill=palette.TEXT_SOFT)
            canvas.line(plot_left, y + 60, plot_right, y + 60, stroke=palette.GRID,
                        stroke_width=1)
            continue
        for position, (drill, value, verdict) in enumerate(sorted(members,
                                                                   key=lambda item: item[1])):
            x = to_x(value)
            y_point = y + 34 + (position % 7) * 4
            _marker(canvas, "circle", x, y_point, 3.2,
                    palette.VERDICT_COLORS.get(verdict, palette.TEXT_SOFT),
                    palette.VERDICT_COLORS.get(verdict, palette.TEXT_SOFT))
            if len(members) <= 25:
                canvas.text(x + 6, y_point + 3, _clip(drill, 44), size=7,
                            fill=palette.TEXT_SOFT)
        median = stats.percentile([value for _drill, value, _verdict in members], 0.5)
        x = to_x(median)
        canvas.line(x, y + 14, x, y + 62, stroke=palette.RULE, stroke_width=1.4)
        canvas.text(x, y + 74, "median %s SD" % _number(median, 2), size=8,
                    anchor="middle", fill=palette.TEXT)
        canvas.line(plot_left, y + 62, plot_right, y + 62, stroke=palette.GRID,
                    stroke_width=1)
    for tick in (0.0, 0.15, 0.30, 0.45):
        if tick > maximum:
            continue
        x = to_x(tick)
        canvas.line(x, top + 10, x, top + 2 * band_height + gap + 20,
                    stroke=palette.GRID, stroke_width=1,
                    dash="4,3" if tick else None)
        canvas.text(x, top + 2 * band_height + gap + 34, "%s" % _number(tick, 2), size=7.5,
                    anchor="middle", fill=palette.TEXT_SOFT)
    canvas.text((plot_left + plot_right) / 2.0, top + 2 * band_height + gap + 48,
                "largest class mean shift of the drill (absolute value, pooled SD units)",
                size=8.5, anchor="middle", fill=palette.TEXT_SOFT)

    # the distribution over the three verdict groups
    canvas.text(left, panel_b_top - 10,
                "The same shift over the three verdict groups", size=10, weight="bold",
                fill=palette.TEXT)
    bins = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.45, 0.60, 1.0]
    groups = [
        (verdicts.RED, [item for item in shifts if item[2] == verdicts.RED]),
        (verdicts.YELLOW, [item for item in shifts if item[2] == verdicts.YELLOW]),
        (verdicts.GREEN, green),
    ]
    histogram_left = left + 60
    histogram_right = width - 190
    base = panel_b_top + histogram_height

    def bin_of(value):
        for index in range(len(bins) - 1):
            if bins[index] <= value < bins[index + 1]:
                return index
        return len(bins) - 2

    max_count = 1
    counted = {}
    for name, members in groups:
        counts = [0] * (len(bins) - 1)
        for _drill, value, _verdict in members:
            counts[bin_of(value)] += 1
        counted[name] = counts
        max_count = max(max_count, max(counts) if counts else 0)
    slot = (histogram_right - histogram_left) / float(len(bins) - 1)
    bar_width = slot * 0.72
    for group_index, (name, members) in enumerate(groups):
        counts = counted[name]
        for index, count in enumerate(counts):
            if not count:
                continue
            x = histogram_left + slot * index + (slot - bar_width) / 2.0
            height_bar = histogram_height * count / float(max_count)
            canvas.rect(x, base - height_bar, bar_width, height_bar,
                        fill=palette.VERDICT_COLORS.get(name, palette.TEXT_SOFT))
            canvas.text(x + bar_width / 2.0, base - height_bar - 4, str(count), size=7.5,
                        anchor="middle", fill=palette.TEXT)
        canvas.text(histogram_right + 14,
                    base - histogram_height + 14 + 15 * group_index,
                    "%s: %d drill%s" % (name, len(members),
                                       "" if len(members) == 1 else "s"),
                    size=8.5, fill=palette.VERDICT_COLORS.get(name, palette.TEXT_SOFT))
    canvas.line(histogram_left, base, histogram_right, base, stroke=palette.AXIS,
                stroke_width=1)
    for index, edge in enumerate(bins[:-1]):
        x = histogram_left + slot * index
        canvas.text(x, base + 12, "%s" % _number(edge, 2), size=7, anchor="middle",
                    fill=palette.TEXT_SOFT)
    canvas.text(histogram_left - 6, base - histogram_height, "%d drills" % max_count,
                size=7.5, anchor="end", fill=palette.TEXT_SOFT)
    canvas.text(histogram_left, base + 26,
                "largest class mean shift of the drill (absolute value, pooled SD units)",
                size=8.5, fill=palette.TEXT_SOFT)

    _footer(canvas, footer_lines, legend_y)
    return canvas.to_svg()


# --- artifact 7: the green drill information and cost ranking -------------------------


def green_drill_ranking(context):
    """Artifact 7: the information value and the cost of the green drills."""
    drills = [entry.get("drill_name") for entry in context["drills"]]
    green = [drill for drill in drills if _drill_verdict(context, drill) == verdicts.GREEN]

    left = 16
    width = 980
    top = 118
    panel_a_height = 250
    panel_b_title = top + panel_a_height + 24
    panel_b_top = panel_b_title + 20
    panel_b_height = 280
    legend_y = panel_b_top + panel_b_height + 68

    title = "Which measurements are worth their cost — the green drill ranking"
    subtitle = (
        "Information value = the fall of the cross-validated R2 of the measurement profile "
        "when the drill is dropped (plan section 5.6). Stability = the Spearman rho between "
        "the full sample ranking and the ranking of the leave-one-draft-year-out fold; the "
        "plan calls a ranking stable at rho >= 0.60 in every fold."
    )
    footer = [
        "* The information value is a local implementation of the rule of the plan (section 5.6): "
        "the profile of the standardised measurements of the green drills is reconstructed from "
        "the other drills, and the value of a drill is the fall of the leave-one-athlete-out "
        "cross-validated R2 when the drill is dropped. The repository has no Layer B module, so "
        "the estimator lives in the figures package and is labelled there.",
        "* The cost is reported as three separate columns and never merged: the coverage per "
        "athlete, the attempts per athlete and the reporting effort proxy, which counts the "
        "derived quantities the layer publishes for the drill (the attempt duration, the athlete "
        "level metric, and the combined span for the drills that carry a ball frame).",
        "* The layer fits no model of game performance and estimates no effect: the game side "
        "is not part of this figure.",
    ]
    subtitle_lines = _wrap(subtitle, 10.5, width - 32)
    footer_lines = []
    for line in footer:
        footer_lines.extend(_wrap(line, 8.5, width - 32))
    height = legend_y + 24 + len(footer_lines) * 12

    canvas = Canvas(
        width, height,
        title="Information value and cost of the green drills",
        description=(
            "The leave-one-drill-out information ranking of the green drills with the "
            "stability of the ranking under leave-one-draft-year-out, and the cost of "
            "every drill."
        ),
    )
    _header(canvas, title, subtitle_lines)

    # --- panel A: the information ranking of the green set
    canvas.text(left, top - 10,
                "Information value of the green drills (leave-one-drill-out contribution)",
                size=10, weight="bold", fill=palette.TEXT)
    plot_left = left + 250
    plot_right = width - 200
    if not green:
        canvas.rect(left, top + 4, width - 2 * left, 126, fill="#fdf3f3",
                    stroke=palette.VERDICT_COLORS[verdicts.RED], stroke_width=1.2, rx=4)
        canvas.text(left + 16, top + 34,
                    "The green set is empty: 0 of %d drills are green on this run."
                    % len(drills), size=11, weight="bold",
                    fill=palette.VERDICT_COLORS[verdicts.RED])
        canvas.text(left + 16, top + 56,
                    "The Layer B ranking of the plan is conditional on a non-empty green set, so "
                    "it has no row here. The panel below carries the cost side, which is "
                    "measured for every drill.",
                    size=9, fill=palette.TEXT)
        canvas.text(left + 16, top + 76,
                    "This is the reported result of the run, not a missing figure: the writeup "
                    "has to say that no drill of the battery is comparable across the three "
                    "drafts as it is measured today.",
                    size=9, fill=palette.TEXT)
        canvas.text(left + 16, top + 100,
                    "Counts of the run: %d red, %d yellow, %d green."
                    % (
                        len([d for d in drills if _drill_verdict(context, d) == verdicts.RED]),
                        len([d for d in drills if _drill_verdict(context, d) == verdicts.YELLOW]),
                        len(green),
                    ), size=9, weight="bold", fill=palette.TEXT)
    else:
        stability = context["layer_b"]["stability"]
        fold_rhos = [
            "%s %s" % (fold["held_out_year"], _number(fold["rho"], 2))
            for fold in stability["folds"]
        ]
        note = (
            "Spearman rho between the full sample ranking and the ranking of each "
            "leave-one-draft-year-out fold: %s → the ranking is %s (the plan calls it "
            "stable at rho >= 0.60 in every fold)"
            % (", ".join(fold_rhos), "STABLE" if stability["stable"] else "UNSTABLE")
        )
        rows = []
        for drill in green:
            rows.append((drill, context["layer_b"]["values"].get(drill),
                         (stability.get("by_drill") or {}).get(drill)))
        rows = [row for row in rows if row[1] is not None]
        rows.sort(key=lambda item: -item[1])
        if not rows:
            note = (
                "The green set holds %d drill(s), but the measurement profile cannot be "
                "reconstructed from fewer than three drills, so the information value of "
                "the plan (section 5.6) is n/a here and the ranking has no row. The cost "
                "panel below is measured for every drill." % len(green)
            )
        for index, line in enumerate(_wrap(note, 8.5, width - 2 * plot_left + 200)):
            canvas.text(plot_left, top + 4 + 12 * index, line, size=8.5,
                        fill=palette.TEXT_SOFT)
        if rows:
            maximum = max([row[1] for row in rows] + [0.001]) * 1.2
            axis_bottom = top + panel_a_height - 40
            canvas.line(plot_left, axis_bottom, plot_right, axis_bottom,
                        stroke=palette.AXIS, stroke_width=1)
            canvas.text(plot_left, axis_bottom + 14, "0", size=7.5, fill=palette.TEXT_SOFT)
            canvas.text(plot_right, axis_bottom + 14, _number(maximum, 2), size=7.5,
                        anchor="end", fill=palette.TEXT_SOFT)
            canvas.text((plot_left + plot_right) / 2.0, axis_bottom + 28,
                        "information value (fall of the cross-validated R2 of the profile)",
                        size=8.5, anchor="middle", fill=palette.TEXT_SOFT)
            for index, (drill, value, stability_row) in enumerate(rows):
                y = top + 32 + index * 22
                canvas.text(plot_left - 10, y + 4, _clip(drill, 40), size=8.5, anchor="end",
                            fill=palette.TEXT)
                width_bar = (plot_right - plot_left) * max(value, 0.0) / maximum
                canvas.rect(plot_left, y - 7, width_bar, 12, fill=palette.YEAR_COLORS["2023"])
                canvas.text(plot_right + 12, y + 4, _number(value, 3), size=8,
                            fill=palette.TEXT)
                if stability_row:
                    ranks = [str(rank) if rank is not None else "-"
                             for rank in stability_row["folds"]]
                    canvas.text(plot_right + 12, y + 15,
                                "rank in the folds: %s" % " / ".join(ranks), size=7.5,
                                fill=palette.TEXT_SOFT)

    # --- panel B: the cost of every drill
    canvas.text(left, panel_b_title,
                "Cost of every drill: coverage per athlete against attempts per athlete",
                size=10, weight="bold", fill=palette.TEXT)
    cost_left = left + 70
    cost_right = width - 230
    cost_top = panel_b_top + 8
    cost_bottom = cost_top + panel_b_height - 50
    canvas.line(cost_left, cost_bottom, cost_right, cost_bottom, stroke=palette.AXIS,
                stroke_width=1)
    canvas.line(cost_left, cost_top, cost_left, cost_bottom, stroke=palette.AXIS,
                stroke_width=1)
    for step in range(0, 5):
        value = step / 4.0
        x = cost_left + (cost_right - cost_left) * value
        canvas.line(x, cost_top, x, cost_bottom, stroke=palette.GRID, stroke_width=0.5)
        canvas.text(x, cost_bottom + 13, "%d%%" % int(round(100 * value)), size=7.5,
                    anchor="middle", fill=palette.TEXT_SOFT)
    canvas.text((cost_left + cost_right) / 2.0, cost_bottom + 28,
                "coverage per athlete (mean of the three draft years)", size=8.5,
                anchor="middle", fill=palette.TEXT_SOFT)
    max_attempts = 1.0
    costs = []
    for drill in drills:
        cost = (context.get("cost") or {}).get(drill) or {}
        coverage = cost.get("coverage_mean")
        attempts = cost.get("attempts_per_athlete")
        if attempts is None:
            continue
        max_attempts = max(max_attempts, attempts)
        costs.append((drill, coverage, attempts, _drill_verdict(context, drill)))
    max_attempts *= 1.1
    # a readable set of ticks on the attempts axis
    step_value = 0.5
    while max_attempts / step_value > 4.0:
        step_value *= 2.0
    max_attempts = step_value * (int(max_attempts / step_value) + 1)
    for step in range(0, 5):
        value = max_attempts * step / 4.0
        y = cost_bottom - (cost_bottom - cost_top) * value / max_attempts
        canvas.line(cost_left, y, cost_right, y, stroke=palette.GRID, stroke_width=0.5)
        canvas.text(cost_left - 6, y + 3, _number(value, 1), size=7.5, anchor="end",
                    fill=palette.TEXT_SOFT)
    canvas.text(cost_left, cost_top - 6, "attempts per athlete", size=8.5,
                fill=palette.TEXT_SOFT)
    for drill, coverage, attempts, verdict in costs:
        if coverage is None:
            continue
        x = cost_left + (cost_right - cost_left) * max(0.0, min(1.0, coverage))
        y = cost_bottom - (cost_bottom - cost_top) * min(attempts, max_attempts) / max_attempts
        color = palette.VERDICT_COLORS.get(verdict, palette.TEXT_SOFT)
        _marker(canvas, "circle", x, y, 3.4, color, color)
        if verdict == verdicts.GREEN or len(drills) <= 25:
            canvas.text(x + 6, y + 3, _clip(drill, 40), size=7.5, fill=palette.TEXT)
    for index, name in enumerate((verdicts.RED, verdicts.YELLOW, verdicts.GREEN)):
        legend_x = cost_left + index * 130
        y = cost_bottom + 50
        count = len([d for d in drills if _drill_verdict(context, d) == name])
        canvas.circle(legend_x, y - 3, 3.4, fill=palette.VERDICT_COLORS[name],
                      stroke=palette.VERDICT_COLORS[name])
        canvas.text(legend_x + 9, y, "%s (%d drill%s)" % (name, count,
                                                        "" if count == 1 else "s"),
                    size=8.5, fill=palette.VERDICT_COLORS[name])

    _footer(canvas, footer_lines, legend_y)
    return canvas.to_svg()
