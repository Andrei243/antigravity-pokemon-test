# The female Raticate: the male's script (raticate.py, untouched) through the kit's variant(), with shorter whiskers:
# the same three cream whiskers a side, fanned from the same root on the muzzle, a little over half as long. Nothing
# else differs.
#   blender --background --factory-startup --python sculpts/raticatef.py -- <the export's Raticate+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

rc = sibling("raticate")
SHORT = 0.58                   # her whiskers' length, of his


def whiskers(k):
    # his calls (raticate.py), her length
    for i, d in enumerate([(1, 0.05, 0.4), (1, 0.15, 0.08), (1, 0.25, -0.25)]):
        rc.r.whisker(k, (0.065, -0.24, 0.475), d, 0.1 * SHORT, 0.0075, rc.CREAM, name=f"whisker{i}")


variant("raticate", "raticate", *args(), skip=("whisker*",), own=whiskers)
