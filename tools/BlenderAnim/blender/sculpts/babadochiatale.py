# Babadochia's Tale Form (plan 46 · CP12a, Baba Dochia's last frost): Babadochia's own sculpt (babadochia.py,
# untouched, run through variant()) under the frost:
#   blender --background --factory-startup --python sculpts/babadochiatale.py -- <the export's Babadochia-Tale.glb> <out.glb>
#
# The brief (CP12a): her coats frosted, icicles on their hems, a snow crystal of light on her crook. So: the cream
# coats turned frost-white with blue in their folds, a ring of icicles hanging from the middle tier's hem, and in the
# crook's hook a six-armed snow crystal that gives its own pale light. The face and eyes are the base's to the digit
# (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")

RECOLOR = {
    "#E3D8BC": "#E4EDF6",      # the coats, frosted
    "#F1EBDA": "#F3F7FB",
    "#E9E2CF": "#E9F0F8",
    "#CBBE9C": "#B8CCE0",      # the creases under the hems, the frost's blue
}
ICE, LIGHT = "#BFE4F6", "#CFEFFF"


def own(k):
    P = t.points(k, "coat")
    band = P[(P[:, 2] > 0.28) & (P[:, 2] < 0.46)]
    az = np.arctan2(band[:, 1], band[:, 0])
    rad = np.hypot(band[:, 0], band[:, 1])
    hang = []
    for i in range(22):
        a = -math.pi + 2 * math.pi * (i + 0.5) / 22
        near = np.abs(np.angle(np.exp(1j * (az - a)))) < math.radians(6)
        if not near.any():
            continue
        j = np.argmax(np.where(near, rad, -1))
        p = band[j] * np.array([0.97, 0.97, 1.0])
        hang.append(t.icicle(p + (0, 0, 0.004), 0.05 + 0.03 * ((i * 7) % 3), 0.011))
    k.add("taleicicles", t.joined(hang), ICE, "body", fuse=False, surface="shell")
    lo, hi, mid = t.box(k, "hookice")
    k.add("talecrystal", t.crystal((mid[0] - 0.012, lo[1] - 0.01, mid[2] - 0.035), (0.35, -0.9, 0.1), 0.062), LIGHT,
          "armR", fuse=False, glow=LIGHT)


if __name__ == "__main__":
    src, out = args()
    variant("babadochia", "babadochia", src, out, recolor=RECOLOR, own=own)
