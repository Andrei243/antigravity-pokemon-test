# Mioritar's Tale Form (plan 46 · CP12b, the shepherd's lament of Miorița): Mioritar's own sculpt (mioritar.py,
# untouched, run through variant()) as the flock's watcher in the lament:
#   blender --background --factory-startup --python sculpts/mioritartale.py -- <the export's Mioritar-Tale.glb> <out.glb>
#
# The brief (CP12b): a fir arch with star candles across its back; its cords black. So: the coat in mioritar.py's own
# palette of blacks, its falls set well apart in tone so that the cords still part at the game's size, and over the middle
# of its back, from flank to flank between the collar and the tail, an arch of fir sprigs bound on a dark stave, five
# candles standing on its crown, each burning as a star. The eyes are the base's but for their lids and the mask round
# them; the body under the coat is built of a coarser grain, which pays for the arch. The form's export has the species'
# skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, unit

t = sibling("taleform")
f_ = sibling("firlynx")        # for its sprig of fir

BLACK = dict(cream="#312C30", cream2="#443E42", shade="#5E575B", grey="#1D1A1C", under="#141113", mask="#141214", lid="#363135", ear="#4A4448", earend="#1B181A")
STAVE, FIR, FIR2 = "#4A3524", "#2F5E38", "#47804A"
WAX, STAR = "#EFE3C4", "#FFE27A"

C, RX, RZ = np.array((0.0, 0.035, 0.47)), 0.238, 0.34    # the arch: a half oval over the back, across the body


def on(a, r=0.0):
    return C + ((RX + r) * math.cos(a), 0.0, (RZ + r) * math.sin(a))


def own(k):
    pts = [on(a) for a in np.linspace(math.radians(-14), math.radians(194), 13)]
    k.add("tstave", tube(pts, [0.017] * len(pts), seg=9), STAVE, "body", fuse=False, surface="shell")
    n = 0
    for i, a in enumerate(np.linspace(math.radians(-8), math.radians(188), 11)):
        out, along = unit(math.cos(a) / RX, 0.0, math.sin(a) / RZ), unit(-math.sin(a) * RX, 0.0, math.cos(a) * RZ)
        up = along if a < math.pi / 2 else -along                                                   # both arms' needles point to the crown
        for j, s in enumerate((-1, 1)):
            under, over = f_.sprig(on(a) + out * 0.012 - up * 0.01, unit(*(np.array((0, s, 0)) + up * 0.75 + out * 0.22)), out + np.array((0, 0.35 * s, 0)), 0.125, 0.044, pairs=4, bend=0.12, fat=1.75)
            k.add(f"tfir{n}", under, FIR, "body", fuse=False, surface="leaf"); k.add(f"tfirb{n}", over, FIR2 if (i + j) % 2 else FIR, "body", fuse=False, surface="leaf")
            n += 1
    stars = []
    for i, a in enumerate(np.linspace(math.radians(42), math.radians(138), 5)):
        out = unit(math.cos(a) / RX, 0.0, math.sin(a) / RZ); foot = on(a) + out * 0.012; d = unit(*(out * 0.5 + np.array((0, 0, 1.0)))); top = foot + d * 0.075
        k.add(f"tcandle{i}", tube([foot, top], [0.0125, 0.0115], seg=10), WAX, "body", fuse=False, surface="shell")
        stars.append(t.joined([t.star(top + d * 0.03, (0, -1, 0), 0.036, thick=0.01, turn=math.pi / 2), t.star(top + d * 0.03, (1, 0, 0), 0.03, thick=0.01, turn=math.pi / 2)]))
    k.add("tstars", t.joined(stars), STAR, "body", fuse=False, glow=STAR, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("mioritar", "mioritar", src, out, own=own, palette=BLACK, voxel=0.0175)
