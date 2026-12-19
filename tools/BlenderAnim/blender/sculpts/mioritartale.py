# Mioritar's Tale Form (plan 46 · CP12b, the shepherd's lament of Miorița): Mioritar's own sculpt (mioritar.py,
# untouched, run through variant()) as the flock's watcher in the lament:
#   blender --background --factory-startup --python sculpts/mioritartale.py -- <the export's Mioritar-Tale.glb> <out.glb>
#
# The brief (CP12b): a fir arch with star candles across its back; its cords black. So: the white fleece and its locks
# turned black with charcoal among them, and over the middle of its back, from flank to flank, an arch of fir boughs
# bound on a dark stave, five candles standing on its crown, each burning as a star. The face and eyes are the base's
# to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, unit

t = sibling("taleform")
cd = sibling("codrulynx")      # for its fir bough (add_bough)

RECOLOR = {
    "#EEEAE0": "#2C282A",      # the fleece, black
    "#C6C2BA": "#57524F",      # the grey among it, charcoal
    "#DCD6CA": "#3E393A",      # the paws and brows
    "#A29E98": "#4C4846",      # the ears
}
STAVE, FIR, FIR2 = "#3A2A1C", "#2C5A34", "#3D7040"
WAX, STAR = "#F1E6C8", "#FFE27A"

C, RX, RZ = np.array((0.0, 0.0, 0.44)), 0.26, 0.36    # the arch: a half oval over the back, across the body


def on(a, r=0.0):
    return C + ((RX + r) * math.cos(a), 0.0, (RZ + r) * math.sin(a))


def own(k):
    pts = [on(a) for a in np.linspace(math.radians(12), math.radians(168), 15)]
    k.add("tstave", tube(pts, [0.02] * len(pts), seg=12), STAVE, "body", fuse=False, surface="shell")
    n = 0
    for i, a in enumerate(np.linspace(math.radians(14), math.radians(166), 13)):
        p = on(a)
        out = unit(math.cos(a) / RX, 0.0, math.sin(a) / RZ)
        for j, way in enumerate(((0, -1, 0.15), (0, 1, 0.15))):
            cd.add_bough(k, f"tfir{n}", p, out, way, 0.13, 0.05, 0.026, FIR if (i + j) % 2 else FIR2, "body")
            n += 1
    stars = []
    for i, a in enumerate(np.linspace(math.radians(50), math.radians(130), 5)):
        out = unit(math.cos(a) / RX, 0.0, math.sin(a) / RZ)
        foot = on(a) + out * 0.02
        top = foot + out * 0.055
        k.add(f"tcandle{i}", tube([foot, top], [0.011, 0.011], seg=10), WAX, "body", fuse=False, surface="shell")
        star = t.joined([t.star(top + out * 0.03, (0, -1, 0), 0.034, thick=0.01, turn=math.pi / 2 - a),
                         t.star(top + out * 0.03, (1, 0, 0), 0.026, thick=0.01, turn=0.0)])
        stars.append(star)
    k.add("tstars", t.joined(stars), STAR, "body", fuse=False, glow=STAR, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("mioritar", "mioritar", src, out, recolor=RECOLOR, own=own)
