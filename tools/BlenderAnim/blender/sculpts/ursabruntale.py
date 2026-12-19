# Ursabrun's Tale Form (plan 46 · CP12a, the bear of the mountain's tale): Ursabrun's own sculpt (ursabrun.py,
# untouched, run through variant()) of the mountain:
#   blender --background --factory-startup --python sculpts/ursabruntale.py -- <the export's Ursabrun-Tale.glb> <out.glb>
#
# The brief (CP12a): its mane of granite slabs. So: each lock of the grey mane, root and tip, made one flat-faced slab
# of granite where it stood (the convex hull of the lock), alternately pale and dark stone, and the mane under them
# granite grey. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the
# species' skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, srgb

t = sibling("taleform")

RECOLOR = {
    "#6E6A67": "#76726C",      # the mane, granite
}
SLAB, SLAB2 = "#A29D95", "#827D76"


def own(k):
    roots = [p for p in k.parts if p["name"].startswith("lockroot")]
    tips = [p for p in k.parts if p["name"].startswith("locktip")]
    for i, (r, tp) in enumerate(zip(roots, tips)):
        V, F = hull(np.vstack([r["V"], tp["V"]]))
        tp["V"], tp["F"] = V, F
        tp["color"] = srgb(SLAB if i % 2 == 0 else SLAB2)
        tp["surface"] = "shell"
    k.parts = [p for p in k.parts if not p["name"].startswith("lockroot")]


if __name__ == "__main__":
    src, out = args()
    variant("ursabrun", "ursabrun", src, out, recolor=RECOLOR, own=own)
