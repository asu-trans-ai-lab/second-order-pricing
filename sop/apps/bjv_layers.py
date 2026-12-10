"""GLB-A on Example B (BJV Appendix B): the least child bound of each layer 'which column does subunit k take', each child re-priced. Run: python3 -m sop.apps.bjv_layers"""

from sop.core import dw_lp, exact
from sop.apps import bjv2000
for forcing in ("aggregate", "disaggregate"):
    P = bjv2000.build(forcing=forcing)
    z = dw_lp(P)[0]; v = exact(P)[0]
    print(f"\nBJV {forcing}: subunits {P.subunits}  LP {z:.3f}  v {v}  gap {v-z:.3f} ({100*(v-z)/v:.1f}% of v)")
    base = {k: list(P.by_k[k]) for k in P.subunits}
    for k in P.subunits:
        kids = [dw_lp(P, {**base, k: [j]})[0] for j in base[k]]
        lc = min(kids)
        print(f"  layer '{k}' ({len(kids)} children): least child {lc:.3f}  closes {100*(lc-z)/(v-z) if v>z else 0:.1f}% of gap   children {[round(x,2) for x in kids]}")
