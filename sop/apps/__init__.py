"""Part 5: one adapter per application. Each module has build(**kw) -> Problem and a short docstring that answers the
four questions of the paper: who the subunits are, what a column is, what H, G and Q0 are."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.dirname(os.path.dirname(HERE))
PKG = os.path.dirname(CODE)
BPLAB = os.path.join(CODE, "data", "instances")
DATA = os.environ.get("SOP_DATA") or (os.path.join(CODE, "data") if os.path.isdir(os.path.join(CODE, "data")) else os.path.join(PKG, "data"))
