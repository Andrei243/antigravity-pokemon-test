# Nazdravan's Tale Form (plan 46 · CP12b, the tale of Făt-Frumos's steed, who ate embers and flew him over the world):
# Nazdravan's own sculpt (nazdravan.py, untouched, run through variant()) in its flight:
#   blender --background --factory-startup --python sculpts/nazdravantale.py -- <the export's Nazdravan-Tale.glb> <out.glb>
#
# The brief (CP12b): the wings raised in white-gold fire. So: the folded bronze wings left out, and in their place two
# wings raised high off the shoulders, a bronze arm with its coverts, and every long feather a flame of gold with a
# white-gold heart (Nazdravan's own flames, through its Flames). The face and eyes are the base's to the digit (its KIT:
# eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, slab, ell, unit

nz = sibling("nazdravan")

GOLD, GOLDGLOW, ARM, COVERT = "#FFC63A", "#FFB830", "#82582C", "#6E4A26"
SKIP = ("wingbase*", "covert*", "feather*", "tip*")


def own(k):
    fl = nz.Flames()
    for side in (1, -1):
        bone = f"wing{'R' if side > 0 else 'L'}"
        root = np.array((0.105 * side, -0.13, 0.76))
        a = unit(0.62 * side, 0.3, 0.72)                 # the arm: up, out and a little back
        b = unit(*np.cross(a, (0, 1.0, 0)) * side)       # across it, its trailing side toward the back and down
        if b[1] < 0:
            b = -b
        n = np.cross(a, b)
        cov = [(-0.02, -0.03), (0.12, -0.04), (0.26, -0.035), (0.36, -0.01), (0.34, 0.06), (0.22, 0.1), (0.08, 0.1),
               (-0.02, 0.05)]
        k.add("tcovert" + bone, slab(cov, root, a, b, 0.03), COVERT, bone, fuse=False, surface="hair")
        k.add("tarm" + bone, ell(root + a * 0.03, (0.06, 0.07, 0.07)), ARM, bone, fuse=False)
        # the flight feathers of fire: out from the arm's trailing edge, fanned from straight up at the tip to back
        for i in range(7):
            f = i / 6
            base = root + a * (0.34 - 0.29 * f) + b * 0.06
            d = unit(*(a * (1.0 - 0.75 * f) + b * (0.25 + 0.9 * f) + np.array((0, 0, 0.25))))
            fl.flame(base, d, 0.34 - 0.08 * f, 0.05, bone, side=n, flick=0.25 * side, color=GOLD, glow=GOLDGLOW)
    fl.add_to(k, "twingfire")


if __name__ == "__main__":
    src, out = args()
    variant("nazdravan", "nazdravan", src, out, recolor={}, skip=SKIP, own=own)
