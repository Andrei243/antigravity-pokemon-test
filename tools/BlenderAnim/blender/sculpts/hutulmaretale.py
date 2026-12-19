# Hutulmare's Tale Form (plan 46 · CP12a, the hero's steed fed on embers): Hutulmare's own sculpt (hutulmare.py,
# untouched, run through variant()) as the steed of the tale:
#   blender --background --factory-startup --python sculpts/hutulmaretale.py -- <the export's Hutulmare-Tale.glb> <out.glb>
#
# The brief (CP12a, CP12b): a mane and tail of gold fire, a crest of flame plumes down the neck and one over the brow,
# golden hooves, a white star on the brow, the caparison gone to gold. So: the black mane and tail become gold fire,
# glowing, the forelock left off so the brow shows its white star with a plume of flame standing over it, tongues of
# flame up the crest of the neck and off the tail, the dark hooves gilt, and the red blanket and collar a pale gold
# cloth. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species'
# skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, unit

t = sibling("taleform")
nz = sibling("nazdravan")
hl = sibling("hutulet")

GOLDFIRE, GOLDGLOW, WHITEHOT, STAR = "#F2B636", "#FFC23A", "#FFF0B8", "#FAF6EC"
RECOLOR = {
    hl.HOOF: "#D9AA3E",            # the hooves gilt
    hl.RED: "#E8D294",             # the caparison's red gone to pale gold
}
SKIP = ("mane0", "mane1", "mane2", "mane3")      # the forelock, so the brow's star shows


def own(k):
    for prefix in ("mane", "tail"):
        t.recolour(k, prefix, GOLDFIRE, glow=GOLDGLOW)
    # the white star on the brow, between the eyes and over the long face
    k.add("tstar", t.star((0, -0.488, 0.915), unit(0, -1, 0.42), 0.032, points=4, depth=0.4, thick=0.008), STAR,
          "head", fuse=False, surface="skin")
    fl = nz.Flames()
    # a plume of flame standing over the brow where the forelock was
    fl.flame((0, -0.42, 0.99), (0, -0.25, 1), 0.2, 0.04, "head", side=(1, 0, 0), flick=0.15, color=GOLDFIRE,
             glow=GOLDGLOW)
    # tongues of flame up the crest of the neck, leaning back
    for i in range(5):
        f = i / 4
        root = np.array((0, -0.33, 0.99)) * (1 - f) + np.array((0, -0.12, 0.8)) * f
        bone = "head" if root[1] < -0.2 else "body"
        fl.flame(root, (0.15 if i % 2 else -0.15, 0.6, 0.8), 0.2 - 0.02 * i, 0.042, bone, side=(1, 0, 0),
                 flick=0.25 * (1 if i % 2 else -1), color=GOLDFIRE, glow=GOLDGLOW)
    # and off the tail's fall, low down
    TB = np.array((0, 0.31, 0.7))
    fl.flame(TB + (0.03, 0.12, -0.25), (0.15, 0.6, -0.2), 0.16, 0.036, "tail", side=(1, 0, 0), flick=0.2,
             color=GOLDFIRE, glow=GOLDGLOW)
    fl.add_to(k, "tfire")


if __name__ == "__main__":
    src, out = args()
    variant("hutulmare", "hutulmare", src, out, recolor=RECOLOR, skip=SKIP, own=own)
