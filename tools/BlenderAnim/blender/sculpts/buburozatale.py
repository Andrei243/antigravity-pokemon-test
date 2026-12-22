# Buburoza's Tale Form (plan 46 · CP12a, the Sanziene's midsummer night): Buburoza's own sculpt (buburoza.py,
# untouched, run through variant()) in the tale's colours:
#   blender --background --factory-startup --python sculpts/buburozatale.py -- <the export's Buburoza-Tale.glb> <out.glb>
#
# The brief (CP12a): the wing cases bedstraw gold with lit spots, and a wreath of blooms. So: the red wing cases turned
# the gold of bedstraw (their lining a deeper gold), their raised spots alight, the pink hind wings a pale honey, and a
# wreath of the bouquet's own blooms round the crown of the head, behind the antennae. The face and eyes are the
# base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, srgb

t = sibling("taleform")
b = sibling("buburoza")        # for its bloom (flower()); variant() builds from an import of its own

RECOLOR = {
    "#CE4A34": "#E7B73C",      # the wing cases, bedstraw gold
    "#A8362A": "#C99422",
    "#8E2C24": "#9C6C16",      # their lining
    "#F2A8C4": "#F6DE9A",      # the hind wings, pale honey
    "#DA80A6": "#D9AE52",
}
LIT = "#FFE36A"                # the spots' light


def own(k):
    for p in k.parts:          # the cases' raised spots alight
        if p["name"].startswith("gold"):
            p["color"], p["glow"] = srgb(LIT), LIT
    # the wreath: blooms round the crown, behind the antennae's roots
    hc, hr = b.HC, b.HR
    cols = ("yellow", "white", "yellow", "pink")
    for i in range(11):
        a = math.radians(-150 + 300 * i / 10)          # round the back and sides, the face left clear
        d = np.array([math.sin(a), math.cos(a), 0.0])
        n = np.array([d[0] * 0.55, d[1] * 0.55, 0.84]); n /= np.linalg.norm(n)
        c = hc + n * (hr * 1.04) + (0, 0.012, 0)
        b.flower(k, c, n, cols[i % 4], "head")


if __name__ == "__main__":
    src, out = args()
    variant("buburoza", "buburoza", src, out, recolor=RECOLOR, own=own)
