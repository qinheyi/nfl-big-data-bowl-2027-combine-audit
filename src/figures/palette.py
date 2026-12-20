"""The colours of the artifacts.

Every colour that carries a meaning is paired with a text label or a shape in
the figure that uses it: a verdict is never shown by a colour alone, and the
legend of every figure says what its colours mean.
"""

# --- text and lines ------------------------------------------------------------

TEXT = "#111111"
TEXT_SOFT = "#555555"
TEXT_FAINT = "#8a8a8a"
GRID = "#dcdcdc"
AXIS = "#8a8a8a"
RULE = "#333333"

# --- the three draft years (Okabe-Ito, safe for the common colour blindness) ---

YEAR_COLORS = {
    "2023": "#0072b2",
    "2024": "#d55e00",
    "2025": "#009e73",
}

#: The shape that carries the year where a colour cannot be used.
YEAR_SHAPES = ("circle", "square", "triangle")

# --- the verdicts of the plan, section 5.2 -------------------------------------

VERDICT_COLORS = {
    "RED": "#b2182b",
    "YELLOW": "#c98a12",
    "GREEN": "#1a7f37",
}

#: The text of the verdict, used next to the colour everywhere.
VERDICT_WORDS = {"RED": "RED", "YELLOW": "YELLOW", "GREEN": "GREEN"}


def _hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def _rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(channel)))) for channel in rgb)


def mix(first, second, fraction):
    """A colour between two colours; 0 is the first, 1 the second."""
    fraction = max(0.0, min(1.0, float(fraction)))
    left = _hex_to_rgb(first)
    right = _hex_to_rgb(second)
    return _rgb_to_hex(
        tuple(left[index] + (right[index] - left[index]) * fraction for index in range(3))
    )


def luminance(color):
    """The relative luminance of a colour, 0 (black) to 1 (white)."""
    channels = []
    for channel in _hex_to_rgb(color):
        value = channel / 255.0
        channels.append(value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def readable_on(background):
    """Black or white, whichever reads better on the given background."""
    return "#111111" if luminance(background) > 0.55 else "#ffffff"


# --- the ramps ------------------------------------------------------------------

#: The sequential ramp of the coverage heatmap: light means a low coverage.
COVERAGE_LIGHT = "#f4f8fd"
COVERAGE_DARK = "#08519c"

#: The diverging ramp of the rank agreement matrix: blue is one cohort ranked
#: below the other, red is the other way round, white is no separation.
RANK_LOW = "#2166ac"
RANK_MIDDLE = "#f7f7f7"
RANK_HIGH = "#b2182b"


def coverage_color(value, low=0.0, high=1.0):
    """The colour of a coverage value on the sequential ramp."""
    if value is None:
        return "#f0f0f0"
    if high <= low:
        return COVERAGE_DARK
    fraction = (float(value) - low) / (high - low)
    return mix(COVERAGE_LIGHT, COVERAGE_DARK, max(0.0, min(1.0, fraction)))


def rank_color(value):
    """The colour of a rank separation on the diverging ramp."""
    if value is None:
        return "#f0f0f0"
    value = max(-1.0, min(1.0, float(value)))
    if value < 0:
        return mix(RANK_MIDDLE, RANK_LOW, -value)
    return mix(RANK_MIDDLE, RANK_HIGH, value)


#: The thresholds of the plan, section 5.2, drawn on the figures that carry
#: them.  They are read from the frozen module by the caller; the names are
#: repeated here only so that the figures can label the lines.
SHIFT_YELLOW_LABEL = "yellow bar 0.15 SD"
SHIFT_RED_LABEL = "red bar 0.30 SD"
