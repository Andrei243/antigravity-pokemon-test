# Lunacolac's Tale Form (plan 46 · CP12a, the varcolac that eats the moon, at the eclipse): Lunacolac's own sculpt
# (lunacolac.py, untouched, run through variant()) under the eclipse:
#   blender --background --factory-startup --python sculpts/lunacolactale.py -- <the export's Lunacolac-Tale.glb> <out.glb>
#
# The brief (CP12a): a dark eclipsed sun in a corona behind its head; the crescent in its jaws a blood moon. So: a
# black disc that rises out of the mane behind the head, turned to both of the game's cameras, ringed by a bright rim, the
# one bead of light an eclipse leaves, and a corona of long and short tongues; and the pale crescent in the jaws and its
# craters turned blood red. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has
# the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ell, lathe, torus, outward, unit

t = sibling("taleform")
z_ = sibling("solzmeu")

RECOLOR = {
    "#E9EEFA": "#C4242C",      # the crescent, a blood moon
    "#AEB6CC": "#7E141C",      # its craters
}
DARK, RIM, CORONA, OUTER = "#100D1A", "#FFF0CE", "#FFC978", "#E8843C"


def own(k):
    lo, hi, mid = t.box(k, "skull")
    sc = np.array((mid[0] + 0.035, hi[1] + 0.268, hi[2] + 0.165)); sn = unit(0.36, -0.92, 0.1); R = 0.212
    k.add("taleeclipse", lathe(sc, sn, [(0, -0.016), (R * 0.9, -0.014), (R, 0.0), (R * 0.9, 0.014), (0, 0.016)], seg=60),
          DARK, "head", fuse=False, surface="shell")
    a = unit(*np.cross((0, 0, 1.0), sn)); c = np.cross(sn, a)
    way = lambda th: (math.cos(th) * a + math.sin(th) * c, -math.sin(th) * a + math.cos(th) * c)
    def tongue(th, L, w, bend):
        e, f = way(th); p = sc + e * (R + 0.018)
        return z_.lick([p, p + e * L * 0.3 + f * L * 0.05 * bend, p + e * L * 0.62 - f * L * 0.03 * bend, p + e * L + f * L * 0.16 * bend],
                       [w, w * 0.88, w * 0.46, 0.0012], sn, 0.42)
    gold, ember = [], []
    for i in range(24):
        th = 2 * math.pi * i / 24 + math.pi / 2; s = 1 if (i // 2) % 2 else -1
        if i % 2 == 0:
            gold.append(tongue(th, (0.15, 0.1, 0.12)[(i // 2) % 3], 0.029, s))
        else:
            ember.append(tongue(th, 0.08, 0.0275, s))
    k.add("talecorona", t.joined(gold), CORONA, "head", fuse=False, glow=CORONA, surface="shell")
    k.add("taleember", t.joined(ember), OUTER, "head", fuse=False, glow=OUTER, surface="shell")
    e = way(math.radians(52))[0]
    k.add("talerim", t.joined([torus(sc, sn, R + 0.004, 0.0165, seg=60, rseg=8), outward(ell(sc + e * (R + 0.004), (0.031, 0.031, 0.031), sub=2))]),
          RIM, "head", fuse=False, glow=RIM, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("lunacolac", "lunacolac", src, out, recolor=RECOLOR, own=own)
