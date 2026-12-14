# The female Raichu: the male's script (raichu.py, untouched) through the kit's variant(), the far point of her
# tail's bolt cut off square: the bolt is his to within a fifth of its length from the point, where a short straight
# edge across ends it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/raichuf.py -- <the export's Raichu+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, slab, unit, args

BOLT = "#F7D23E"
# His bolt (raichu.py): its plane and outline; its fourth point is the far tip
TO = np.array([0.155, 0.278, 0.145])
TD = unit(0.6, 0.8, 0)
BOLTP = [(0.0, -0.012), (0.06, -0.022), (0.09, 0.008), (0.23, -0.06), (0.105, 0.072), (0.07, 0.04),
         (0.018, 0.13), (-0.004, 0.012)]
KEEP = 0.7                     # how far toward the tip each of its two edges runs before the cut


def bolt(k):
    before, tip, after = (np.array(BOLTP[i], float) for i in (2, 3, 4))
    a = before + (tip - before) * KEEP
    b = after + (tip - after) * KEEP
    pts = BOLTP[:3] + [tuple(a), tuple(b)] + BOLTP[4:]
    pts = [(1.25 * x, 1.25 * y) for x, y in pts]        # his second signature: a quarter larger
    k.add("tailbolt", slab(pts, TO, TD, (0, 0, 1.0), 0.016), BOLT, "tail", fuse=False)   # his plate, the kit's slab


variant("raichu", None, *args(), skip=("tailbolt",), own=bolt)
