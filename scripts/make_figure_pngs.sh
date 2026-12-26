#!/bin/sh
# Rasterise the six writeup figures from their frozen SVG into PNG.
#
# The figures are deterministic SVG produced by src/figures/render.py and
# frozen as part of the ten published output files.  The Kaggle writeup editor
# takes raster images, so each SVG is rendered by headless Chrome at twice its
# nominal size and written next to it as a PNG in writeup/figures/.
#
#     sh scripts/make_figure_pngs.sh
#
# The PNGs are presentation copies: the SVGs stay the frozen artifacts, and
# nothing here changes a number.

set -e

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ART="$ROOT/reports/artifacts"
OUT="$ROOT/writeup/figures"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

if [ ! -x "$CHROME" ]; then
  echo "Google Chrome not found at $CHROME" >&2
  exit 1
fi

mkdir -p "$OUT"

for svg in "$ART"/artifact_*.svg; do
  name=$(basename "$svg" .svg)
  width=$(sed -n 's/.*<svg[^>]*width="\([0-9]*\)".*/\1/p' "$svg" | head -1)
  height=$(sed -n 's/.*<svg[^>]*height="\([0-9]*\)".*/\1/p' "$svg" | head -1)
  echo "$name: ${width}x${height} -> ${name}.png"
  "$CHROME" --headless --disable-gpu --hide-scrollbars \
    --force-device-scale-factor=2 --window-size="$width,$height" \
    --screenshot="$OUT/$name.png" "file://$svg" >/dev/null 2>&1
done

echo "done: the PNGs of the six figures are in writeup/figures/"
