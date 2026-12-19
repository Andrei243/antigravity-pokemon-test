# Acviltor's Tale Form (plan 46 · CP12b, the tale of the legion's eagle, the standard the soldiers followed over the
# Danube): Acviltor's own sculpt (acviltor.py, untouched, run through variant()) as the eagle of the legion:
#   blender --background --factory-startup --python sculpts/acviltortale.py -- <the export's Acviltor-Tale.glb> <out.glb>
#
# The brief (CP12b): a crimson horsehair plume, streamers, a cape, bronze armour. So: a crest of crimson horsehair
# running fore and aft over the golden crown like a helmet's, two crimson streamers flying back from it; a bronze
# breastplate over the white bib with a ridge down its middle; and a crimson cape from the shoulders down the back
# between the wings. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has
# the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, hull, slab, ribbon, unit

t = sibling("taleform")
spike = sibling("lupling").spike

CRIMSON, CRIMSON2, BRONZE, BRONZE2 = "#A41E28", "#7E1620", "#C8913E", "#946226"
H = np.array([0.0, -0.14, 0.91]); HR = np.array([0.178, 0.17, 0.156])


def own(k):
    # the crest: a ridge of horsehair tufts from over the brow back over the crown, the middle ones tallest
    tufts = []
    for i in range(11):
        f = i / 10
        a = math.radians(-20 + 100 * f)                # from the front of the crown round over to the back
        base = H + np.array((0.0, -math.cos(a) * 0.0 + math.sin(a) * HR[1] * 0.95, math.cos(a) * HR[2] * 0.96))
        up = unit(0.0, math.sin(a) * 0.6 + 0.45, math.cos(a))
        L = 0.11 + 0.06 * math.sin(math.pi * f)
        for dx in (-0.016, 0.016):
            tufts.append(spike(base + (dx, 0, 0), up, L, 0.03, 0.012, side=(0, 1, 0)))
    k.add("tcrest", t.joined(tufts), CRIMSON, "head", fuse=False, surface="fur")
    # two streamers flying back from the crest's foot behind the crown
    for s in (1, -1):
        root = H + np.array((0.02 * s, HR[1] * 0.8, HR[2] * 0.4))
        pts = [root + np.array((0.05 * s * f + 0.02 * s * math.sin(f * 6), 0.3 * f, -0.12 * f)) for f in np.linspace(0, 1, 6)]
        k.add(f"tstreamer{'RL'[s < 0]}", ribbon(pts, [0.03, 0.03, 0.028, 0.026, 0.022, 0.0], thick=0.01,
                                                 face=(s * 0.8, 0.0, 0.6)), CRIMSON2, "head", fuse=False,
              surface="cloth")
    # the breastplate over the bib: a shell of bronze, a ridge down its middle and a rim round it
    k.add("tbreast", ell((0.0, -0.2, 0.6), (0.12, 0.05, 0.1), rot=(-14, 0, 0)), BRONZE, "body", fuse=False,
          surface="metal")
    k.add("tridge", tube([(0.0, -0.247, 0.68), (0.0, -0.252, 0.6), (0.0, -0.238, 0.52)], [0.011, 0.012, 0.01], seg=10),
          BRONZE2, "body", fuse=False, surface="metal")
    # the cape: from the shoulders down the back between the wings, a little flared
    origin = np.array((0.0, 0.11, 0.77))
    ez = unit(0, 0.42, -1)
    outline = [(-0.12, 0.0), (0.12, 0.0), (0.16, 0.22), (0.18, 0.44), (0.1, 0.47), (0.0, 0.44), (-0.1, 0.47),
               (-0.18, 0.44), (-0.16, 0.22)]
    k.add("tcape", slab(outline, origin, np.array((1.0, 0, 0)), ez, 0.018), CRIMSON, "body", fuse=False,
          surface="cloth")
    k.add("tclasp", tube([(-0.13, 0.08, 0.78), (0.0, 0.11, 0.79), (0.13, 0.08, 0.78)], [0.013] * 3, seg=10), BRONZE,
          "body", fuse=False, surface="metal")


if __name__ == "__main__":
    src, out = args()
    variant("acviltor", "acviltor", src, out, recolor={}, own=own)
