# Solzmeu's Tale Form (plan 46 · CP12a, the zmeu of the folk tales with the sun it stole): Solzmeu's own sculpt
# (solzmeu.py, untouched, run through variant()) with the sun at its height:
#   blender --background --factory-startup --python sculpts/solzmeutale.py -- <the export's Solzmeu-Tale.glb> <out.glb>
#
# The brief (CP12a): a white-hot sun in a wheel of long rays. So: the stolen disc and its ring turned white-hot, and
# its fourteen short rays given up for a wheel of twenty long ones, alternately gold and white, reaching well past the
# shoulders. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species'
# skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, unit

t = sibling("taleform")

RECOLOR = {
    "#FFDC5A": "#FFFBEA",      # the sun, white-hot
    "#FFB12A": "#FFEFB0",      # its ring
}
GOLD, WHITE = "#FFC23A", "#FFF4CC"


def own(k):
    sc = np.array((0.07, 0.25, 1.42)); sn = unit(0.25, -1, 0.05)
    a_ = np.cross(sn, (0, 0, 1.0)); a_ /= np.linalg.norm(a_); b_ = np.cross(sn, a_)
    rays = ([], [])
    for i in range(20):
        th = 2 * math.pi * i / 20 + 0.1
        e = math.cos(th) * a_ + math.sin(th) * b_
        f = -math.sin(th) * a_ + math.cos(th) * b_
        L = 0.44 if i % 2 == 0 else 0.36
        r0 = sc + e * 0.2
        rays[i % 2].append(hull([r0 + f * 0.034 + sn * 0.013, r0 + f * 0.034 - sn * 0.013, r0 - f * 0.034 + sn * 0.013,
                                 r0 - f * 0.034 - sn * 0.013, sc + e * L + f * 0.006, sc + e * L - f * 0.006]))
    k.add("talerays", t.joined(rays[0]), GOLD, "body", fuse=False, glow=GOLD, surface="shell")
    k.add("talerays2", t.joined(rays[1]), WHITE, "body", fuse=False, glow=WHITE, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("solzmeu", "solzmeu", src, out, recolor=RECOLOR, skip=("sunrays",), own=own)
