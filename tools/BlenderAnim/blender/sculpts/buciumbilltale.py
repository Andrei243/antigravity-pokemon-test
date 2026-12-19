# Buciumbill's Tale Form (plan 46 · CP12a, the alphorn's call): Buciumbill's own sculpt (buciumbill.py, untouched,
# run through variant()) with the tale's light:
#   blender --background --factory-startup --python sculpts/buciumbilltale.py -- <the export's Buciumbill-Tale.glb> <out.glb>
#
# The brief (CP12a): its horn in a ring of light, its mantle and crest violet. So: the grey-blue mantle and tail turned
# violet, the grey curls of the crest violet and lilac with deep violet among them, and a ring of light standing round
# the horn's bell. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the
# species' skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, torus

t = sibling("taleform")

RECOLOR = {
    "#8E9DB0": "#8C6CC8",      # the mantle and tail
    "#6F7E92": "#6A4CA4",
    "#8C99A5": "#9A7AD6",      # the crest's curls
    "#A9B3BC": "#BCA6E8",
    "#3F6A50": "#53357E",      # the dark among them
}
LIGHT = "#B48CFF"


def own(k):
    lo, hi, mid = t.box(k, "bore")              # the bell's mouth
    root = t.box(k, "hornroot")[2]
    d = mid - root
    d /= np.linalg.norm(d)
    k.add("talering", torus(mid + d * 0.03, d, 0.14, 0.014, seg=64, rseg=12), LIGHT, "head", fuse=False, glow=LIGHT)


if __name__ == "__main__":
    src, out = args()
    variant("buciumbill", "buciumbill", src, out, recolor=RECOLOR, own=own)
