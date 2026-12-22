# Solzmeu's Tale Form (plan 46 · CP12a, the zmeu of the folk tales with the sun it stole): Solzmeu's own sculpt
# (solzmeu.py, untouched, run through variant()) with the sun at its height:
#   blender --background --factory-startup --python sculpts/solzmeutale.py -- <the export's Solzmeu-Tale.glb> <out.glb>
#
# The brief (CP12a): a white-hot sun in a wheel of long rays. So: the stolen disc and its ring turned white-hot, and
# its short flames given up for a wheel of twenty long rays that burst from it, alternately gold and white, reaching well
# past the horns and the wing. Everything stands on the base's own sun (its SC and SN), wherever the base hangs it. The
# face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, unit

t = sibling("taleform")
z_ = sibling("solzmeu")

RECOLOR = {
    "#FFDC5A": "#FFFBEA",      # the sun, white-hot
    "#FFB12A": "#FFEFB0",      # its ring
}
GOLD, WHITE = "#FFBE34", "#FFF4CC"


def own(k):
    sc, sn = z_.SC, z_.SN
    a = unit(*np.cross((0, 0, 1.0), sn)); c = np.cross(sn, a)
    rays = ([], [])
    def ray(i, th, r0, r1, L, w, back):
        """A blade with a ridge down each face, broadest at r1, its point laid back so that the wheel is a shallow dish."""
        e, f = math.cos(th) * a + math.sin(th) * c, -math.sin(th) * a + math.cos(th) * c
        at = lambda r, x, z: sc + e * r + f * x + sn * (z - back * max(r - 0.25, 0))
        rays[i % 2].append(hull([at(r0, w * 0.5, 0), at(r0, -w * 0.5, 0), at(r0, 0, 0.012), at(r0, 0, -0.012), at(r1, w, 0), at(r1, -w, 0), at(r1, 0, 0.018), at(r1, 0, -0.018), at(L, w * 0.05, 0), at(L, -w * 0.05, 0), at(L, 0, 0.0015), at(L, 0, -0.0015)]))
    for i in range(20):
        th = 2 * math.pi * i / 20 + math.pi / 2
        # (the two that lie along the wing are short: longer, their points come out through its skin as it beats)
        ray(i, th, 0.246, 0.283, {7: 0.35, 8: 0.42}.get(i, 0.43 if i % 2 else 0.54), 0.0385 if i % 2 == 0 else 0.0335, 0.42)
        ray(i + 1, th, 0.1, 0.122, 0.205, 0.0165, 0.0)                        # and the short ones that leap from the disc to its ring
    k.add("talerays", t.joined(rays[0]), GOLD, "body", fuse=False, glow=GOLD, surface="shell")
    k.add("talerays2", t.joined(rays[1]), WHITE, "body", fuse=False, glow=WHITE, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("solzmeu", "solzmeu", src, out, recolor=RECOLOR, skip=("sunrays",), own=own)
