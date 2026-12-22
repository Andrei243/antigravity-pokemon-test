# Mumapadura's Tale Form (plan 46 · CP12a, the mother of the forest by night): Mumapadura's own sculpt
# (mumapadura.py, untouched, run through variant()) crowned:
#   blender --background --factory-startup --python sculpts/mumapaduratale.py -- <the export's Mumapadura-Tale.glb> <out.glb>
#
# The brief (CP12a): a crown of bare boughs from her hump, foxfire at their ends. So: seven bare boughs of dark bark
# rising and forking from the hump in a ring, each tip bearing a small foxfire light of her own green. The face and
# eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell

t = sibling("taleform")

BARK, GLOW = "#3A3326", "#7FE0A8"


def own(k):
    lo, hi, mid = t.box(k, "hump")
    base = np.array((mid[0], mid[1] + 0.02, hi[2] - 0.05))
    boughs, lights = [], []
    for i in range(7):
        a = math.pi * (0.15 + 0.7 * i / 6)                # a fan from the left round the back to the right
        out = np.array((math.cos(a), math.sin(a) * 0.8 + 0.25, 0.0))
        out /= np.linalg.norm(out)
        p0 = base + out * 0.05
        p1 = p0 + out * 0.1 + (0, 0, 0.08)
        p2 = p1 + out * 0.12 + (0, 0, 0.06)
        boughs.append(tube([p0, p1, p2], [0.02, 0.013, 0.007]))
        side = np.array((-out[1], out[0], 0.0))
        twig = p1 + side * 0.06 + out * 0.03 + (0, 0, 0.08)
        boughs.append(tube([p1, twig], [0.01, 0.005]))
        lights.append(ell(p2 + (0, 0, 0.014), (0.02, 0.02, 0.024), sub=2))
        lights.append(ell(twig + (0, 0, 0.012), (0.014, 0.014, 0.017), sub=2))
    k.add("taleboughs", t.joined(boughs), BARK, "body", fuse=False, surface="leaf")
    k.add("talefoxfire", t.joined(lights), GLOW, "body", fuse=False, glow=GLOW)


if __name__ == "__main__":
    src, out = args()
    variant("mumapadura", "mumapadura", src, out, own=own)
