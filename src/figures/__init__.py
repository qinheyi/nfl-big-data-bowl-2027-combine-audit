"""The writeup artifacts of the analysis plan, section 6.

The plan commits eight artifacts: two markdown tables and six figures.  This
package renders them from the machine readable output of Layer A (and, where a
figure needs them, of Layer A'), and it does so with the standard library
only: this machine has no matplotlib, and the figures have to be embeddable in
a markdown writeup, so every figure is written as hand built SVG.

The modules are:

``svg``       a very small deterministic SVG writer
``palette``   the colours of the artifacts and their ramps
``data``      reading a Combine file set, in the official schema or in the
              schema of the structural stand-in
``layer_a_data``  the machine readable Layer A input of the figures: the
              canonical cells file plus the per year pair detail the figures
              need
``layer_b``   the local implementation of the Layer B information value of
              plan section 5.6 (the repository has no Layer B module)
``tables``    the two markdown tables (artifacts 1 and 8)
``charts``    the six figures (artifacts 2 to 7)
``render``    the command line entry point

Nothing here decides a threshold, a rule or a verdict: every number is read
from the frozen plan files or from the output of the frozen Layer A estimator.
"""

__all__ = [
    "charts",
    "data",
    "layer_a_data",
    "layer_b",
    "palette",
    "render",
    "svg",
    "tables",
]
