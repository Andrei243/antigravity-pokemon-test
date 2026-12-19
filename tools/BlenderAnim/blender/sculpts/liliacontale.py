# Liliacon's Tale Form (plan 46 · CP12a, the eclipse): Liliacon's own sculpt (liliacon.py, untouched, run through
# variant()) in the eclipse:
#   blender --background --factory-startup --python sculpts/liliacontale.py -- <the export's Liliacon-Tale.glb> <out.glb>
#
# The brief (CP12a): a dark sun behind it between its wings, its wings gone blood-black and the insides of its ears
# red. So: the membranes and their violet insides a blood-black and a deep red, the ears' violet rings red, and behind
# its back, framed by the raised fingers of its wings, an eclipsed sun: a near-black disc with a glowing corona of rays
# round it. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export is the base's
# skeleton set 0.005 higher, so the whole body is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, lathe, ring_band, outward, unit, slab, srgb

t = sibling("taleform")
ll = sibling("liliacon")

ECLIPSE, CORONA, CORONAGLOW = "#100C1A", "#FFD07A", "#FFC060"
RECOLOR = {
    ll.VIOLET: "#C83C3C",
    ll.VIOLETDARK: "#8E2030",
    ll.VIOLETLIGHT: "#EC6054",
    ll.EARCORE: "#3A1218",
}
C = np.array((0.0, 0.2, 0.64))      # the dark sun's middle, behind the back between the wings
R = 0.17


BLOODBLACK = "#48162A"


def own(k):
    t.lift(k, 0.005)
    # the membranes by their own pieces: their brown is the fur's to within what recolor tells apart
    mem = srgb(ll.MEMBRANE)
    for p in k.parts:
        c = np.asarray(p["color"], float)
        if not p["fuse"] and p["surface"] == "leather" and c.ndim == 1 and np.abs(c[:3] - mem).max() < 2e-3:
            p["color"] = srgb(BLOODBLACK)
    n = unit(0, -1, 0.12)
    k.add("tdisc", lathe(C, n, [(0, -0.008), (R, -0.008), (R, 0.008), (0, 0.008)], seg=48), ECLIPSE, "body",
          fuse=False, surface="shell")
    k.add("tcorona", outward(ring_band(C + n * 0.004, n, R + 0.012, 0.018, thick=0.012)), CORONA, "body",
          fuse=False, glow=CORONAGLOW, surface="shell")
    rays = []
    a_ = np.cross(n, (1.0, 0, 0))
    a_ /= np.linalg.norm(a_)
    b_ = np.cross(n, a_)
    for i in range(14):
        a = 2 * math.pi * (i + 0.5) / 14
        d = math.cos(a) * a_ + math.sin(a) * b_
        if (C + d * R)[2] < 0.5:     # none down into the back
            continue
        L = 0.07 if i % 2 == 0 else 0.045
        p = C + n * 0.002 + d * (R + 0.02)
        rays.append(slab([(0, -0.011), (L, 0), (0, 0.011)], p, d, np.cross(n, d), 0.008))
    k.add("trays", outward(t.joined(rays)), CORONA, "body", fuse=False, glow=CORONAGLOW, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("liliacon", "liliacon", src, out, recolor=RECOLOR, own=own)
