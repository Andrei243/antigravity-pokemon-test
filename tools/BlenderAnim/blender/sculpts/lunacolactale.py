# Lunacolac's Tale Form (plan 46 · CP12a, the varcolac that eats the moon, at the eclipse): Lunacolac's own sculpt
# (lunacolac.py, untouched, run through variant()) under the eclipse:
#   blender --background --factory-startup --python sculpts/lunacolactale.py -- <the export's Lunacolac-Tale.glb> <out.glb>
#
# The brief (CP12a): a dark eclipsed sun in a corona behind its head; the crescent in its jaws a blood moon. So: a
# black disc standing behind the head, ringed by a glowing corona and its short flares, and the pale crescent in the
# jaws and its craters turned blood red. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The
# form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, lathe, torus, unit

t = sibling("taleform")

RECOLOR = {
    "#E9EEFA": "#B8242C",      # the crescent, a blood moon
    "#AEB6CC": "#7E141C",      # its craters
}
DARK, CORONA = "#120F1C", "#FFD8A0"


def own(k):
    lo, hi, mid = t.box(k, "skull")
    sc = np.array((0.0, hi[1] + 0.07, mid[2] + 0.12)); sn = unit(0, -1, 0.15)
    k.add("taleeclipse", lathe(sc, sn, [(0, -0.012), (0.2, -0.012), (0.205, 0.0), (0.2, 0.012), (0, 0.012)], seg=56),
          DARK, "head", fuse=False, surface="shell")
    a_ = np.cross(sn, (0, 0, 1.0)); a_ /= np.linalg.norm(a_); b_ = np.cross(sn, a_)
    flares = [torus(sc, sn, 0.218, 0.014)]
    for i in range(16):
        th = 2 * math.pi * i / 16
        e = math.cos(th) * a_ + math.sin(th) * b_
        f = -math.sin(th) * a_ + math.cos(th) * b_
        L = 0.3 if i % 2 == 0 else 0.265
        r0 = sc + e * 0.215
        flares.append(hull([r0 + f * 0.022 + sn * 0.008, r0 + f * 0.022 - sn * 0.008, r0 - f * 0.022 + sn * 0.008,
                            r0 - f * 0.022 - sn * 0.008, sc + e * L]))
    k.add("talecorona", t.joined(flares), CORONA, "head", fuse=False, glow=CORONA, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("lunacolac", "lunacolac", src, out, recolor=RECOLOR, own=own)
