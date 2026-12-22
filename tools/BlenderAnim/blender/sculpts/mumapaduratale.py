# Mumapadura's Tale Form (plan 46 · CP12a, the mother of the forest by night): Mumapadura's own sculpt
# (mumapadura.py, untouched, run through variant()) crowned:
#   blender --background --factory-startup --python sculpts/mumapaduratale.py -- <the export's Mumapadura-Tale.glb> <out.glb>
#
# The brief (CP12a): a crown of bare boughs from her hump, foxfire at their ends. So: seven bare boughs of dark bark,
# crooked and forked like the one behind her shoulder, rising from the hump in a fan that both of the game's cameras see
# broad, a foxfire light of her own green at every tip; the ferns that stood there are left out. The face and eyes are the
# base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged. The hump's place,
# the turn of her body and the boughs' making are mumapadura.py's own, so the crown follows them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ell

mp = sibling("mumapadura")
t = sibling("taleform")
m = sibling("murgila")

WOOD, GLOW = "#43382B", "#7FE0A8"
ACROSS = np.array([0.853, 0.522, 0.0])          # across the picture of both cameras
UP = np.array([0, 0, 1.0])


def own(k):
    d = mp.Dress(k, mp.YAW)
    top = d.out(mp.HUMP) + UP * mp.HUMPR[2] * 0.55
    deep = np.array([-0.522, 0.853, 0.0])
    boughs, lights = [], []
    for i in range(7):
        a = math.radians(-58 + 21 * i); L = (0.25, 0.27, 0.25, 0.28, 0.25, 0.28, 0.26)[i]
        e = ACROSS * math.sin(a) + UP * math.cos(a) + deep * (0.18 if i % 2 else -0.1)
        side = ACROSS * math.cos(a) - UP * math.sin(a)
        p = top + ACROSS * math.sin(a) * 0.075 + deep * 0.02
        g = 1 if i % 2 else -1
        S = mp.bough(p, e, L, 0.021, [(0.5, e * 0.7 + side * g, 0.4), (0.72, e * 0.8 - side * g * 0.9, 0.34)], bend=side * (0.12 * math.sin(a)) + UP * 0.05)
        boughs += S
        lights += [ell(np.array(V[np.argmax((V - p) @ e)] if j == 0 else V[np.argmax(((V - p) @ e) + abs((V - p) @ side))]), np.array((1, 1, 1.15)) * (0.0205 if j == 0 else 0.0155), sub=2) for j, (V, F) in enumerate(S)]
    P, F = t.joined(boughs)
    m.tint(k, "taleboughs", (P, F), mp.bark(P, F, np.tile(mp.srgb(WOOD), (len(P), 1)), size=0.004), "body", surface="leaf")
    k.add("talefoxfire", t.joined(lights), GLOW, "body", fuse=False, glow=GLOW)


if __name__ == "__main__":
    src, out = args()
    variant("mumapadura", "mumapadura", src, out, skip=("fern*",), own=own)
