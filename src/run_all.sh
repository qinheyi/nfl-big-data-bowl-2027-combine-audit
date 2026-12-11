#!/bin/sh
# Run every exploration script in order, against the competition data.
#
#   sh scripts/run_all.sh
#   NFL_DATA_DIR=/path/to/csvs sh scripts/run_all.sh
#
# The data folder is taken from NFL_DATA_DIR, otherwise data/raw, otherwise data.
# Without the real files the scripts exit with status 2 and print what is missing.
set -e

HERE=$(cd "$(dirname "$0")/.." && pwd)
PY=${PYTHON:-python3}

"$PY" "$HERE/src/02_profile.py"
"$PY" "$HERE/src/02b_reconcile_row_counts.py"
"$PY" "$HERE/src/03_check_stopwatch.py"
"$PY" "$HERE/src/04_check_drill_coverage.py"
"$PY" "$HERE/src/05_check_entity_aliases.py"
"$PY" "$HERE/src/06_build_data_dictionary.py"
"$PY" "$HERE/src/12_check_units.py"
"$PY" "$HERE/src/check_leakage.py"

printf '\n[run_all] reports written to %s\n' "$HERE/reports"
