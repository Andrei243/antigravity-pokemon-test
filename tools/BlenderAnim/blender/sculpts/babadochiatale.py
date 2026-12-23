# Babadochia's Tale Form (plan 46 · CP12a, Baba Dochia's last frost): Babadochia's own sculpt (babadochia.py) under the
# frost:
#   blender --background --factory-startup --python sculpts/babadochiatale.py -- <the export's Babadochia-Tale.glb> <out.glb>
#
# The brief (CP12a): her coats frosted, icicles on their hems, a snow crystal of light on her crook. So the cream and grey
# coats are turned to frost, white on their curls and blue in their folds, the shawl a deeper ice; long icicles hang close
# round the hems and from her cuffs; and in the crook's hook hangs a six-armed snow crystal that gives its own pale light. The
# base is built by its own function with these tones, and everything added stands on the base's own places.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import args, sibling, unit, outward

t, b = sibling("taleform"), sibling("babadochia")

SNOW = ("#E9F2F9", "#CFE2F2", "#A5C8E8", "#6D9ACB")
FROST = ("#D3E6F4", "#B7D3EA", "#8BB2D8", "#5E8ABB")
DEEP = ("#A9C6E2", "#8FB1D4", "#6B91BD", "#4A709E")
PALE = ("#C2DAEE", "#A5C5E1", "#7DA4CE", "#557FB0")
LIGHT = "#D5F2FF"


def own(k, W, F):
    S, d = W.S, b.d; I = []
    for coat, spots in ((W.hems[0], ((-50, 0.055), (32, 0.055), (92, 0.06), (166, 0.06), (240, 0.055))), (W.hems[1], ((-60, 0.09), (-8, 0.07), (62, 0.095), (88, 0.08), (108, 0.1), (147, 0.085), (186, 0.1), (224, 0.085), (256, 0.09)))):
        for a, L in spots:
            p = d.under(coat, a, 0.006 * S); I.append((p, min(L * S, p[2] - 0.004 * S), 0.0135 * S))
    d.ice(k, "taleice", I)
    c = np.array(((0.279 + 0.853 * 0.017) * S, (-0.058 + 0.522 * 0.017) * S, 0.486 * S)); n = unit(0.52, -0.85, 0.1)
    k.add("talecrystal", outward(t.crystal(c + n * 0.03 * S, n, 0.062 * S, thick=0.016 * S)), LIGHT, "body", fuse=False, glow=LIGHT)
    for p in k.parts:                                                                       # it moves as the staff does
        if p["name"] == "talecrystal":
            p["share"] = d.HELD


if __name__ == "__main__":
    src, out = args()
    b.babadochia(src, out, snow=SNOW, cream=FROST, grey=DEEP, pale=PALE, own=own)
