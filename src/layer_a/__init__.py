"""Layer A — cross year comparability of the Combine drill attempts.

The package holds the Layer A half of the analysis:

* ``features``  — attempts, athlete metrics, cells and coverage built from the
  official Combine CSVs (D1-D8).
* ``stats``     — the comparability statistics, the resampling machinery and the
  detection limit (D9-D12).
* ``verdicts``  — the verdict rules of section 5.2.
* ``run_layer_a`` — the command line entry point.

Only the Python standard library is used, so the layer runs on the same
interpreter as the rest of the repository.
"""

import os
import sys

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

__all__ = ["features", "stats", "verdicts"]
