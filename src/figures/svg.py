"""A very small deterministic SVG writer.

The writeup needs figures that can be embedded in a markdown file and read on
a screen, and this machine has no matplotlib.  The writer therefore builds the
SVG text itself: only the standard library, no font embedding, no external
resource, and the same input always produces the same bytes (nothing here
writes a timestamp).

The API is deliberately tiny: a canvas with a size, a few primitives, and a
``to_svg`` that returns the document.
"""

#: The font stack of every figure.  The first name that the reader's machine
#: has is used; the sizes are in pixels.
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"

#: The font stack of the monospaced parts (file names, commands).
MONO = "Menlo, Consolas, Courier New, monospace"


def escape(text):
    """Escape a text for XML."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def number(value):
    """A coordinate, written without a trailing zero.

    The writer rounds to two decimals so that the output of two runs of the
    same input is byte identical.
    """
    if value is None:
        return "0"
    rounded = round(float(value), 2)
    if rounded == int(rounded):
        return str(int(rounded))
    return ("%.2f" % rounded).rstrip("0").rstrip(".")


class Canvas(object):
    """An SVG document under construction."""

    def __init__(self, width, height, title="", description=""):
        self.width = float(width)
        self.height = float(height)
        self.title = title
        self.description = description
        self._elements = []

    # --- primitives ----------------------------------------------------------

    def rect(self, x, y, width, height, fill="none", stroke="none", stroke_width=1.0,
             opacity=None, rx=0.0):
        """An axis aligned rectangle."""
        parts = [
            'x="%s"' % number(x),
            'y="%s"' % number(y),
            'width="%s"' % number(max(width, 0.0)),
            'height="%s"' % number(max(height, 0.0)),
            'fill="%s"' % fill,
        ]
        if stroke != "none":
            parts.append('stroke="%s"' % stroke)
            parts.append('stroke-width="%s"' % number(stroke_width))
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        if rx:
            parts.append('rx="%s"' % number(rx))
        self._elements.append("<rect %s/>" % " ".join(parts))
        return self

    def line(self, x1, y1, x2, y2, stroke="#333333", stroke_width=1.0, dash=None,
             opacity=None, cap="butt"):
        """A straight line."""
        parts = [
            'x1="%s"' % number(x1),
            'y1="%s"' % number(y1),
            'x2="%s"' % number(x2),
            'y2="%s"' % number(y2),
            'stroke="%s"' % stroke,
            'stroke-width="%s"' % number(stroke_width),
            'stroke-linecap="%s"' % cap,
        ]
        if dash:
            parts.append('stroke-dasharray="%s"' % dash)
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        self._elements.append("<line %s/>" % " ".join(parts))
        return self

    def polyline(self, points, stroke="#333333", stroke_width=1.0, fill="none",
                 dash=None, opacity=None):
        """A polyline through the given ``(x, y)`` points."""
        if not points:
            return self
        parts = [
            'points="%s"' % " ".join("%s,%s" % (number(x), number(y)) for x, y in points),
            'fill="%s"' % fill,
            'stroke="%s"' % stroke,
            'stroke-width="%s"' % number(stroke_width),
            'stroke-linejoin="round"',
            'stroke-linecap="round"',
        ]
        if dash:
            parts.append('stroke-dasharray="%s"' % dash)
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        self._elements.append("<polyline %s/>" % " ".join(parts))
        return self

    def polygon(self, points, fill="#333333", stroke="none", stroke_width=1.0,
                opacity=None):
        """A closed polygon."""
        if not points:
            return self
        parts = [
            'points="%s"' % " ".join("%s,%s" % (number(x), number(y)) for x, y in points),
            'fill="%s"' % fill,
        ]
        if stroke != "none":
            parts.append('stroke="%s"' % stroke)
            parts.append('stroke-width="%s"' % number(stroke_width))
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        self._elements.append("<polygon %s/>" % " ".join(parts))
        return self

    def circle(self, cx, cy, radius, fill="none", stroke="#333333", stroke_width=1.0,
               opacity=None):
        """A circle."""
        parts = [
            'cx="%s"' % number(cx),
            'cy="%s"' % number(cy),
            'r="%s"' % number(radius),
            'fill="%s"' % fill,
        ]
        if stroke != "none":
            parts.append('stroke="%s"' % stroke)
            parts.append('stroke-width="%s"' % number(stroke_width))
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        self._elements.append("<circle %s/>" % " ".join(parts))
        return self

    def text(self, x, y, content, size=11.0, fill="#111111", anchor="start",
             weight="normal", family=None, opacity=None, style=None):
        """A piece of text.

        ``y`` is the baseline of the text, so a line of text is placed with
        ``y`` and the next one with ``y + size * 1.25``.
        """
        parts = [
            'x="%s"' % number(x),
            'y="%s"' % number(y),
            'font-family="%s"' % (family or FONT),
            'font-size="%s"' % number(size),
            'fill="%s"' % fill,
        ]
        if anchor != "start":
            parts.append('text-anchor="%s"' % anchor)
        if weight != "normal":
            parts.append('font-weight="%s"' % weight)
        if opacity is not None:
            parts.append('opacity="%s"' % number(opacity))
        if style:
            parts.append('font-style="%s"' % style)
        self._elements.append("<text %s>%s</text>" % (" ".join(parts), escape(content)))
        return self

    # --- the document --------------------------------------------------------

    def to_svg(self):
        """The document."""
        head = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" '
            'viewBox="0 0 %s %s" role="img">' % (
                number(self.width), number(self.height),
                number(self.width), number(self.height),
            ),
        ]
        if self.title:
            head.append("<title>%s</title>" % escape(self.title))
        if self.description:
            head.append("<desc>%s</desc>" % escape(self.description))
        head.append('<rect x="0" y="0" width="%s" height="%s" fill="#ffffff"/>' % (
            number(self.width), number(self.height),
        ))
        return "\n".join(head + self._elements + ["</svg>", ""])
