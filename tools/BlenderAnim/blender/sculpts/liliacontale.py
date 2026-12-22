# Liliacon's Tale Form (plan 46 · CP12a, the eclipse): Liliacon's own sculpt (liliacon.py, run through variant()) in the
# eclipse:
#   blender --background --factory-startup --python sculpts/liliacontale.py -- <the export's Liliacon-Tale.glb> <out.glb>
#
# The brief (CP12a): a dark sun behind it between its wings, its wings gone blood-black and the insides of its ears
# red. So: the membranes blood-black without and a deep red within, the ears' lit linings and their rings red, and behind
# its shoulders, framed by the raised fingers of its wings, an eclipsed sun: a near-black disc turned toward the game's
# front view, with a thin burning rim and a corona of rays round it. The face, the eyes and the fur are the base's. The
# form's export is the base's skeleton set 0.004 higher, so the whole body is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, lathe, ring_band, outward, unit, slab

t = sibling("taleform")
ll = sibling("liliacon")

ECLIPSE, CORONA, CORONAGLOW, OUTER = "#100C1A", "#FFC45C", "#F0A030", "#F08838"
TONE = {ll.VIOLET: "#8C2232", ll.VIOLETDARK: "#7A1428", ll.VIOLETLIGHT: "#E2483E", ll.EARCORE: "#FF8A5C", ll.EARGLOW: "#C83028",
        ll.MEMBRANE: "#3E1420", ll.MEMBRANELIT: "#5A1E2C", }
C = np.array((0.035, 0.15, 0.565))      # the dark sun's middle, behind the shoulders and between the wings
R = 0.155


def own(k):
    t.lift(k, 0.004)
    n = unit(0.3, -1, 0.1); a_ = unit(*np.cross(n, (1.0, 0, 0))); b_ = np.cross(n, a_)
    k.add("tdisc", lathe(C, n, [(0, -0.009), (R, -0.009), (R + 0.004, 0), (R, 0.009), (0, 0.009)], seg=56), ECLIPSE, "body", fuse=False, surface="shell")
    k.add("tcorona", outward(ring_band(C, n, R + 0.009, 0.02, thick=0.014)), CORONA, "body", fuse=False, glow=CORONAGLOW, surface="shell")
    for tag, colour, count, off, lengths, w in (("trays", CORONA, 16, 0.5, (0.075, 0.045), 0.0135), ("trays2", OUTER, 16, 0.0, (0.032, 0.032), 0.01)):
        rays = []
        for i in range(count):
            a = 2 * math.pi * (i + off) / count; d = math.cos(a) * a_ + math.sin(a) * b_
            if (C + d * R)[2] < 0.46:     # none down into the back
                continue
            rays.append(slab([(0, -w), (lengths[i % 2], 0), (0, w)], C + d * (R + 0.014), d, np.cross(n, d), 0.009))
        k.add(tag, outward(t.joined(rays)), colour, "body", fuse=False, glow=CORONAGLOW, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("liliacon", "liliacon", src, out, own=own, tone=TONE, coarse=1.05)
