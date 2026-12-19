# Hribarde's Tale Form (plan 46 · CP12a, the old mushroom of the night forest's tale): Hribarde's own sculpt
# (hribarde.py, untouched, run through variant()) by night:
#   blender --background --factory-startup --python sculpts/hribardetale.py -- <the export's Hribarde-Tale.glb> <out.glb>
#
# The brief (CP12a): a night-dark cap, a curtain of moss from its brim, foxfire stalks, glowing cracks. So: the brown
# cap turned the blue-black of the night forest, its cracks a pale foxfire green, the small mushrooms on it foxfire
# that gives its own light, and a curtain of moss strands hanging all round the brim. The face and eyes are the
# base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube

t = sibling("taleform")

RECOLOR = {
    "#8C4A26": "#2C2A40",      # the cap, night-dark
    "#B47A52": "#4A4668",      # its shine
    "#5A2C16": "#8CF2B4",      # its cracks, foxfire
}
FOXFIRE, MOSS = "#9CFFC0", "#4E7A34"


def own(k):
    t.recolour(k, "shroom", FOXFIRE, glow=FOXFIRE)
    P = t.points(k, "cap")
    rim = P[P[:, 2] < 0.66]
    az = np.arctan2(rim[:, 1], rim[:, 0])
    rad = np.hypot(rim[:, 0], rim[:, 1])
    strands = []
    for i in range(30):
        a = -math.pi + 2 * math.pi * (i + 0.5) / 30
        if abs(np.angle(np.exp(1j * (a + math.pi / 2)))) < math.radians(38):
            continue                                   # the face stays clear (it looks down -Y)
        near = np.abs(np.angle(np.exp(1j * (az - a)))) < math.radians(5)
        if not near.any():
            continue
        j = np.argmax(np.where(near, rad, -1))
        p = rim[j] * np.array([0.96, 0.96, 1.0])
        L = 0.12 + 0.06 * ((i * 5) % 3)
        sway = 0.012 * math.sin(i * 1.7)
        strands.append(tube([p + (0, 0, 0.01), p + (sway, 0, -L * 0.5), p + (sway * 1.5, 0, -L)], [0.016, 0.013, 0.008]))
    k.add("talemoss", t.joined(strands), MOSS, "head", fuse=False, surface="leaf")


if __name__ == "__main__":
    src, out = args()
    variant("hribarde", "hribarde", src, out, recolor=RECOLOR, own=own)
