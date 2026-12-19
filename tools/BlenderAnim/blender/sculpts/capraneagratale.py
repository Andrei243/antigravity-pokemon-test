# Capraneagra's Tale Form (plan 46 · CP12a, the black goat of the winter's tale): Capraneagra's own sculpt
# (capraneagra.py, untouched, run through variant()) in ice:
#   blender --background --factory-startup --python sculpts/capraneagratale.py -- <the export's Capraneagra-Tale.glb> <out.glb>
#
# The brief (CP12a): horns and plates of ice, frost on the ridge, icicles at the chin and the belly. So: the slate
# horns turned clear ice blue, the stone armour plates and pebbles ice, the black ridge along the back frosted white,
# a beard of icicles under the chin and a row of them along the belly. The face and eyes are the base's to the digit
# (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")

RECOLOR = {
    "#5E6878": "#A9D9F2",      # the horns, ice
    "#8F897E": "#C4E6F6",      # the stone plates, ice
    "#6E695F": "#8FC6E4",
}
ICE, FROST = "#BFE4F6", "#E6F2F8"


def own(k):
    t.recolour(k, "ridge", FROST)
    lo, hi, mid = t.box(k, "muzzle")
    chin = [t.icicle((x, lo[1] + 0.05, lo[2] + 0.012), L, 0.008) for x, L in ((-0.02, 0.045), (0.0, 0.065), (0.02, 0.045))]
    k.add("talechin", t.joined(chin), ICE, "head", fuse=False, surface="shell")
    blo, bhi, bmid = t.box(k, "barrel")
    belly = []
    for i, y in enumerate(np.linspace(-0.12, 0.17, 6)):
        for x in (-0.05, 0.05):
            belly.append(t.icicle((x, y, blo[2] + 0.018), 0.035 + 0.02 * (i % 2), 0.009))
    k.add("talebelly", t.joined(belly), ICE, "body", fuse=False, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("capraneagra", "capraneagra", src, out, recolor=RECOLOR, own=own)
