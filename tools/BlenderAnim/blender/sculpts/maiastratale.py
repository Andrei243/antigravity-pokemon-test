# Maiastra's Tale Form (plan 46 · CP12b, the tale of the wonder bird whose song is sought for the king at midsummer):
# Maiastra's own sculpt (maiastra.py, untouched, run through variant()) in its song:
#   blender --background --factory-startup --python sculpts/maiastratale.py -- <the export's Maiastra-Tale.glb> <out.glb>
#
# The brief (CP12b): the train fanned in a wheel of midsummer gold. So: the long tail that swept down behind left out,
# and in its place the train raised and fanned behind the body in a wheel, its plumes gold, pale gold and flame by
# turns, a glowing gold sun at each plume's end. The face and eyes are the base's to the digit (its KIT: eyes.* lines).
# The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ell, lathe, unit

mt = sibling("maiastra")
t = sibling("taleform")

GOLD, GOLDLT, FLAME, SUN = mt.GOLD, mt.GOLDLT, mt.FLAME, "#FFC22E"
ROOT = np.array((0.0, 0.13, 0.54))


def own(k):
    n = 13
    suns = []
    for j in range(n):
        th = math.radians(-96 + 192 * j / (n - 1))        # from low on -X up over the top to low on +X
        L = 0.4 + 0.05 * math.cos(th)
        d = np.array((math.sin(th), 0.0, math.cos(th)))
        back = np.array((0.0, 0.12 + 0.05 * abs(math.sin(th)), 0.0))
        p0 = ROOT + d * 0.03
        p1 = ROOT + d * L * 0.35 + back * 0.4
        p2 = ROOT + d * L * 0.7 + back * 0.8
        p3 = ROOT + d * L + back
        col = (GOLD, GOLDLT, FLAME)[j % 3]
        k.add(f"tplume{j}", mt.plume([p0, p1, p2, p3], 0.035, 0.12, (0, -1, 0.0)), col, "tail", fuse=False,
              surface="fur")
        c = p3 + np.array((0, -0.012, 0)) - d * 0.03
        suns.append(lathe(c, (0, -1, 0), [(0, -0.01), (0.044, -0.01), (0.048, 0), (0.044, 0.01), (0, 0.01)], seg=24))
    k.add("tsuns", t.joined(suns), SUN, "tail", fuse=False, glow=SUN, surface="metal")


if __name__ == "__main__":
    src, out = args()
    variant("maiastra", "maiastra", src, out, recolor={}, skip=("plume*",), own=own)
