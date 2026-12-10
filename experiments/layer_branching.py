"""Section 5.2: branching by layers against the most fractional row on Example 3 (c0207), with the LP bound and with
the augmented bound of Corollary 1 at each node. Prints nodes and bound solves. (core.tree; layers = core.row_layers)"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
sys.path.insert(0, _ROOT)
from sop import core
from sop.apps import gap
P = gap.build()
for nb in ("lp", "al"):
    for rule in ("mf", "layer"):
        r = core.tree(P, node_bound=nb, rule=rule)
        print(f"bound {nb:2s} rule {rule:5s}: v = {r['value']:g}, nodes {r['nodes']}, bound solves {r['solves']}, proven {r['proven']}")
